"""Real loopback Uvicorn acceptance with no persistent fixture data."""
from contextlib import contextmanager
import os
from pathlib import Path
from queue import Empty, Queue
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase

import httpx

from phase01_support import V1, reading, temporary_settings
from plantiq_api.security import issue_token

BACKEND = Path(__file__).resolve().parents[1] / "apps" / "backend"
PROCESS_STARTUP_TIMEOUT = 60
SERVER = """
import sys
import threading
import uvicorn
from plantiq_api.main import create_app
server = uvicorn.Server(uvicorn.Config(create_app(), host='127.0.0.1', port=0,
                                       access_log=False, proxy_headers=False))
def shutdown():
    sys.stdin.readline()
    server.should_exit = True
threading.Thread(target=shutdown, daemon=True).start()
server.run()
"""
PROVISION = """
import os
import sys
from unittest.mock import patch
from plantiq_api.manage import main
sys.argv[0] = 'manage'
with patch('plantiq_api.manage.getpass', return_value=os.environ['PLANTIQ_TEST_PASSWORD']):
    raise SystemExit(main())
"""


class RuntimeAcceptanceTests(TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory(prefix="plantiq-runtime-"))
        self.settings = temporary_settings(directory)
        settings_fields = set(type(self.settings).model_fields)
        self.env = {key: value for key, value in os.environ.items() if key.lower() not in settings_fields}
        self.password = issue_token()
        self.env.update({
            "APP_ENV": "test", "APP_MODE": "SIMULATION", "DATABASE_URL": self.settings.database_url,
            "PYTHONPATH": str(BACKEND), "PLANTIQ_TEST_PASSWORD": self.password,
        })
        self.assertFalse(self.settings.database_path.exists())

    def run_cli(self, *args, code=None):
        entry = ["-c", code] if code is not None else ["-m", "plantiq_api.manage"]
        result = subprocess.run([sys.executable, "-B", *entry, *args], env=self.env,
                                capture_output=True, text=True, timeout=PROCESS_STARTUP_TIMEOUT)
        self.assertNotIn(self.password, result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0)
        return result.stdout.strip()

    @contextmanager
    def server(self):
        logs = []
        events = Queue()
        with subprocess.Popen([sys.executable, "-u", "-B", "-c", SERVER], env=self.env,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True) as process:
            def read_logs():
                for line in process.stdout:
                    logs.append(line)
                    match = re.search(r"Uvicorn running on (http://127\.0\.0\.1:\d+)", line)
                    if match:
                        events.put(match[1])
                events.put(None)

            worker = Thread(target=read_logs, daemon=True)
            worker.start()
            try:
                try:
                    address = events.get(timeout=PROCESS_STARTUP_TIMEOUT)
                except Empty:
                    self.fail("Uvicorn did not report startup in time")
                self.assertIsNotNone(address)
                with httpx.Client(base_url=address, timeout=5, trust_env=False) as client:
                    yield client, logs
            finally:
                if process.poll() is None:
                    process.stdin.write("shutdown\n")
                    process.stdin.flush()
                try:
                    process.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
                    self.fail("Uvicorn did not stop cleanly")
                worker.join(timeout=2)
                self.assertEqual(process.returncode, 0)
                self.assertTrue(any("Application shutdown complete" in line for line in logs))

    def response(self, response, status):
        self.assertEqual(response.status_code, status)
        return response.json() if status != 204 else None

    def login(self, client, username):
        payload = self.response(client.post(V1 + "/auth/login", json={
            "username": username, "password": self.password,
        }), 200)
        return {"Authorization": f"Bearer {payload['access_token']}"}

    def test_actual_http_simulation_acceptance_and_restart(self):
        self.assertEqual(self.run_cli("migrate"), "SIMULATION schema version 0006.")
        self.assertEqual(self.run_cli("migrate"), "SIMULATION schema version 0006.")
        for username in ("runtime-owner", "runtime-other"):
            self.assertEqual(self.run_cli("create-user", "--username", username, "--display-name", "Fixture",
                                          code=PROVISION), "User provisioned.")

        with self.server() as (client, before_logs):
            self.assertEqual(self.response(client.get("/health"), 200),
                             {"project": "PlantIQ", "status": "ok", "phase": "00", "mode": "foundation"})
            self.assertIn(V1 + "/readings", self.response(client.get("/openapi.json"), 200)["paths"])
            docs = client.get("/docs")
            self.assertEqual(docs.status_code, 200)
            self.assertIn("Swagger UI", docs.text)

            owner = self.login(client, "runtime-owner")
            plant = self.response(client.post(V1 + "/plants", headers=owner, json={"name": "Runtime fixture"}), 201)
            device = self.response(client.post(V1 + "/devices", headers=owner, json={
                "plant_id": plant["id"], "device_identifier": "sim-runtime", "device_name": "Fixture",
                "device_kind": "VIRTUAL",
            }), 201)
            device_headers = {"X-Device-Token": device["device_token"]}
            sample = reading(device_id="sim-runtime", sample_id="runtime-sim-fixture", source="SIMULASI")
            received = self.response(client.post(V1 + "/readings", headers=device_headers, json=sample), 201)
            self.assertEqual(received["source"], "SIMULASI")
            plant_url = V1 + f"/plants/{plant['id']}"
            latest = self.response(client.get(plant_url + "/latest", headers=owner), 200)
            self.assertEqual(latest["latest_received"], received)
            self.assertEqual(latest["latest_valid_state"]["freshness"], "FRESH")
            old_history = self.response(client.get(plant_url + "/readings", headers=owner), 200)
            duplicate = self.response(client.post(V1 + "/readings", headers=device_headers, json=sample), 200)
            self.assertEqual(duplicate, received)
            self.assertEqual(self.response(client.get(plant_url + "/readings", headers=owner), 200), old_history)
            self.assertEqual(len(old_history["items"]), 1)
            self.response(client.post(V1 + "/readings", headers=device_headers, json={**sample, "temperature_c": 999}), 422)
            self.response(client.get(plant_url + "/readings"), 401)
            outsider = self.login(client, "runtime-other")
            self.response(client.get(plant_url + "/readings", headers=outsider), 404)
            self.assertEqual(self.response(client.get(V1 + "/plants", headers=outsider), 200), [])

        with self.server() as (client, after_logs):
            self.assertEqual(self.response(client.get(plant_url + "/readings", headers=owner), 200), old_history)
            self.assertEqual(self.response(client.get(plant_url, headers=owner), 200), plant)
            session = self.login(client, "runtime-owner")
            self.response(client.post(V1 + "/auth/logout", headers=session), 204)
            self.response(client.get(V1 + "/auth/me", headers=session), 401)
        logs = "".join(before_logs + after_logs)
        for sensitive in (self.password, device["device_token"], owner["Authorization"].split()[1],
                          outsider["Authorization"].split()[1], session["Authorization"].split()[1]):
            self.assertNotIn(sensitive, logs)
