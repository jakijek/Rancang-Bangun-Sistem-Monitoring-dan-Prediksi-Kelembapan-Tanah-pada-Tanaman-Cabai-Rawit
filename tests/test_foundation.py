"""Phase 00 tests (dependencies required for API test, no skip)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "apps" / "backend"))

from check_foundation import EXPECTED_PROTOTYPES, verify  # noqa: E402


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


class FoundationTests(unittest.TestCase):
    def test_required_structure(self):
        self.assertEqual(verify(), [])

    def test_prototypes_immutable(self):
        for name, expected in EXPECTED_PROTOTYPES.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((ROOT / "prototypes" / name).read_bytes()).hexdigest(), expected)

    def test_validator_detects_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "copy"
            shutil.copytree(ROOT / "prototypes", target / "prototypes")
            # Copy only prototypes: validator may report missing other files, but must catch the changed byte.
            original = target / "prototypes" / next(iter(EXPECTED_PROTOTYPES))
            with original.open("ab") as f:
                f.write(b"<!-- changed -->")
            self.assertTrue(any("SHA-256 mismatch" in e for e in verify(target)))

    def test_manifest_tampering_cannot_hide_prototype_change(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "copy"
            shutil.copytree(ROOT / "prototypes", target / "prototypes")
            p = target / "prototypes" / "manifest.json"
            data = json.loads(p.read_text())
            name = next(iter(EXPECTED_PROTOTYPES))
            html = p.parent / name
            html.write_bytes(html.read_bytes() + b"<!-- changed -->")
            data["files"][name] = hashlib.sha256(html.read_bytes()).hexdigest()
            p.write_text(json.dumps(data))
            problems = verify(target)
            self.assertTrue(any("manifest differs" in e for e in problems))
            self.assertTrue(any("SHA-256 mismatch" in e for e in problems))

    def test_health_api(self):
        from fastapi.testclient import TestClient
        from plantiq_api.main import app
        with TestClient(app) as client:
            result = client.get("/health")
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json(), {"project": "PlantIQ", "status": "ok", "phase": "00", "mode": "foundation"})
            self.assertEqual(client.get("/api/v1/readings").status_code, 404)

    def test_preview_http_bytes(self):
        handler = partial(QuietHandler, directory=str(ROOT / "prototypes"))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for name, expected in EXPECTED_PROTOTYPES.items():
                    with self.subTest(name=name):
                        url = f"http://127.0.0.1:{server.server_port}/" + quote(name)
                        with urlopen(url, timeout=3) as response:
                            self.assertEqual(response.status, 200)
                            self.assertEqual(hashlib.sha256(response.read()).hexdigest(), expected)
            finally:
                server.shutdown()
                thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
