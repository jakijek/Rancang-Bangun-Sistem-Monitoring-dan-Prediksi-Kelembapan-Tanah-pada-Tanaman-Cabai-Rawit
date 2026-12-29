"""No dependencies: check structure and immutable prototype hashes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_PROTOTYPES = {
    "PlantIQ_Obsidian_Champagne(2).html": "21425ca2022427f185929af8648c997680e28c97a816ec7b560a49f2f6cb2ea0",
    "PlantIQ_APK_Prototype(2).html": "5787af737a24d99b429c8ab259a15b771823e13f9af2e56a41e184f7151381aa",
}
REQUIRED = (
    "AGENTS.md", "README.md", "PROMPT.md", "TASKS.md", "PROGRESS.md", "CHANGELOG.md",
    "SECURITY.md", ".env.example", ".gitignore", ".gitattributes", ".editorconfig",
    ".vscode/settings.json", ".github/workflows/foundation.yml",
    "docs/FINAL_SPEC.md", "docs/ROADMAP.md", "docs/HARDWARE_WIRING.md",
    "docs/DATASET.md", "docs/AI_PLAN.md", "docs/API_CONTRACT.md", "docs/UI_UX.md",
    "docs/DEPLOYMENT.md", "docs/ACCEPTANCE.md", "docs/REFERENCES.md",
    "apps/backend/plantiq_api/main.py", "apps/backend/requirements.txt",
    "apps/backend/requirements-dev.txt", "apps/web/README.md", "apps/mobile/README.md",
    "firmware/README.md", "ml/README.md", "data/raw/README.md",
    "data/public/README.md", "data/processed/README.md", "models/README.md",
    "prototypes/manifest.json", "scripts/serve_prototypes.py", "tests/test_foundation.py",
)


def verify(root: Path = ROOT) -> list[str]:
    """Return detected errors, independent of caller's cwd."""
    errors = [f"Missing/empty file: {p}" for p in REQUIRED
              if not (root / p).is_file() or not (root / p).stat().st_size]
    manifest_path = root / "prototypes" / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest != {"algorithm": "sha256", "files": EXPECTED_PROTOTYPES}:
            errors.append("Prototype manifest differs from approved baseline.")
    except (OSError, ValueError):
        errors.append("Prototype manifest unreadable.")
    for name, expected in EXPECTED_PROTOTYPES.items():
        path = root / "prototypes" / name
        if not path.is_file():
            errors.append(f"Missing prototype: {name}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            errors.append(f"SHA-256 mismatch: {name}")
    return errors


if __name__ == "__main__":
    problems = verify()
    if problems:
        for item in problems:
            print(f"FAIL: {item}")
        raise SystemExit(1)
    print("PASS: required files and immutable prototype hashes")
    for name, sha in EXPECTED_PROTOTYPES.items():
        print(f"{sha}  {name}")
