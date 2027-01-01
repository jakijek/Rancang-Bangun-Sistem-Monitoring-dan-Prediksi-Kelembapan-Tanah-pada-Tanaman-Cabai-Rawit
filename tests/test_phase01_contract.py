"""API shape, safe errors, browser origin policy and local provisioning."""
from pathlib import Path
from unittest.mock import patch

from phase01_support import ApiCase, V1, PASSWORD
from plantiq_api.manage import main as manage
from plantiq_api.security import issue_token


class ContractTests(ApiCase):
    settings_overrides = {"allowed_origins": ("http://127.0.0.1:3300",)}

    def test_openapi_schemes_response_and_phase_scope(self):
        spec = self.expect(self.client.get("/openapi.json"), 200)
        paths = spec["paths"]
        self.assertEqual(set(paths), {
            "/health", V1 + "/auth/login", V1 + "/auth/me", V1 + "/auth/logout", V1 + "/plants",
            V1 + "/plants/{plant_id}", V1 + "/devices", V1 + "/devices/{device_id}",
            V1 + "/devices/{device_id}/rotate-credential", V1 + "/devices/{device_id}/deactivate", V1 + "/readings",
            V1 + "/plants/{plant_id}/latest", V1 + "/plants/{plant_id}/readings",
            V1 + "/plants/{plant_id}/readings/statistics",
            V1 + "/telemetry/capabilities",
            V1 + "/monitoring/context",
            V1 + "/plants/{plant_id}/thresholds", V1 + "/plants/{plant_id}/thresholds/reset",
            V1 + "/plants/{plant_id}/predictions", V1 + "/plants/{plant_id}/watering",
            V1 + "/plants/{plant_id}/notifications", V1 + "/plants/{plant_id}/notifications/preferences",
            V1 + "/telegram/status", V1 + "/telegram/link/request", V1 + "/telegram/binding",
            V1 + "/telegram/preferences", V1 + "/telegram/test-message", V1 + "/telegram/deliveries",
            V1 + "/mobile/installations/register", V1 + "/mobile/installations/{installation_id}",
            V1 + "/mobile/notifications", V1 + "/mobile/notifications/{event_id}",
            V1 + "/mobile/notifications/{event_id}/read", V1 + "/mobile/notifications/read-all",
            V1 + "/mobile/plants/{plant_id}/watering",
        })
        self.assertEqual(paths[V1 + "/readings"]["post"]["security"], [{"DeviceToken": []}])
        self.assertEqual(paths[V1 + "/telemetry/capabilities"]["get"]["security"], [{"DeviceToken": []}])
        self.assertEqual(paths[V1 + "/monitoring/context"]["get"]["security"], [{"UserBearer": []}])
        self.assertEqual(paths[V1 + "/plants/{plant_id}/readings/statistics"]["get"]["security"], [{"UserBearer": []}])
        self.assertEqual(paths[V1 + "/auth/me"]["get"]["security"], [{"UserBearer": []}])
        models = spec["components"]["schemas"]
        self.assertNotIn("password_hash", models["UserView"]["properties"])
        self.assertNotIn("credential_hash", models["DeviceView"]["properties"])
        self.assertNotIn("device_token", models["DeviceView"]["properties"])
        self.assertIn("200", paths[V1 + "/readings"]["post"]["responses"])
        self.assertIn("201", paths[V1 + "/readings"]["post"]["responses"])
        self.assertIn("409", paths[V1 + "/readings"]["post"]["responses"])
        self.assertTrue(self.client.get("/docs").is_success)

    def test_cors_allowlist(self):
        for origin, expected in (("http://127.0.0.1:3300", 200), ("http://example.invalid", 400)):
            preflight = self.client.options(V1 + "/readings", headers={
                "Origin": origin, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "X-Device-Token, Content-Type",
            })
            self.assertEqual(preflight.status_code, expected)
            if expected == 200:
                self.assertEqual(preflight.headers["Access-Control-Allow-Origin"], origin)
            else:
                self.assertNotIn("Access-Control-Allow-Origin", preflight.headers)
        response = self.client.get(V1 + "/auth/me", headers={"Origin": "http://127.0.0.1:3300"})
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], "http://127.0.0.1:3300")
        self.assertNotIn("Access-Control-Allow-Credentials", response.headers)

    def test_body_limit_safe_errors_and_bind_parameters(self):
        owner = self.owner()
        fixture = issue_token()
        huge = self.client.post(V1 + "/plants", headers=owner, content=b"x" * 16385)
        self.assertEqual(self.expect(huge, 413)["error"]["code"], "BODY_TOO_LARGE")
        chunks = iter([b"x" * 9000, b"x" * 9000])
        self.expect(self.client.post(V1 + "/plants", headers=owner, content=chunks), 413)
        malformed = self.client.post(V1 + "/plants", headers={**owner, "Content-Type": "application/json"}, content=b"{")
        self.expect(malformed, 422)
        rejected = self.client.post(V1 + "/plants", headers=owner, json={"name": 10, fixture: fixture})
        info = self.expect(rejected, 422)["error"]
        self.assertEqual(info["request_id"], rejected.headers["X-Request-ID"])
        self.assertNotIn(fixture, rejected.text)
        self.assertNotIn(owner["Authorization"].split()[1], rejected.text)
        self.assertNotIn(str(self.settings.database_path), rejected.text)
        self.assertNotIn("Traceback", rejected.text)
        plant = self.create_plant(owner, "O'Brien's cabai")
        self.assertEqual(plant["name"], "O'Brien's cabai")
        login = self.client.post(V1 + "/auth/login", json={"username": "owner'fixture", "password": fixture})
        self.expect(login, 422)
        self.assertNotIn(fixture, login.text)

    def test_cli_uses_hidden_prompt_and_does_not_echo_password(self):
        args = ["manage", "create-user", "--username", "cliowner", "--display-name", "CLI fixture"]
        environment = {"APP_MODE": "SIMULATION", "APP_ENV": "test", "DATABASE_URL": self.settings.database_url}
        with patch("sys.argv", args), patch.dict("os.environ", environment, clear=True), \
                patch("plantiq_api.manage.getpass", side_effect=[PASSWORD, PASSWORD]) as prompt, patch("builtins.print") as output:
            self.assertEqual(manage(), 0)
        self.assertEqual(prompt.call_count, 2)
        self.assertTrue(all(PASSWORD not in str(call) for call in output.call_args_list))
        self.login("cliowner")

    def test_gitignore_patterns_cover_local_secrets_environment_and_database(self):
        ignore = (Path(__file__).resolve().parents[1] / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertTrue({".env", ".env.*", "!.env.example", ".venv/", "*.sqlite3", "*.sqlite3-wal",
                         "*.sqlite3-shm", "*.db", "*.log"} <= set(ignore))
