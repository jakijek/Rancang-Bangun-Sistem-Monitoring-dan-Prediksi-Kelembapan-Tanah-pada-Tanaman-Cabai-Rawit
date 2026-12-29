"""Authentication, ownership and device lifecycle acceptance."""
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update

from phase01_support import ApiCase, PASSWORD, V1, reading
from plantiq_api.database import utc_text
from plantiq_api.models import AuthSession, Device, User
from plantiq_api.security import disable_user, issue_token


class AuthenticationTests(ApiCase):
    def test_provision_login_and_current_identity(self):
        user = self.provision("Fixture")
        with self.db.session() as session:
            stored = session.get(User, user.id)
            self.assertTrue(stored.password_hash.startswith("$argon2id$"))
            self.assertNotEqual(stored.password_hash, PASSWORD)
        headers = self.login("FIXTURE")
        me = self.expect(self.client.get(V1 + "/auth/me", headers=headers), 200)
        self.assertEqual((me["id"], me["username"]), (user.id, "fixture"))
        self.assertNotIn("password", me)
        self.assertNotIn("password_hash", me)
        with self.db.session() as session:
            row = session.scalar(select(AuthSession).where(AuthSession.user_id == user.id))
            self.assertNotEqual(row.token_hash, headers["Authorization"].split()[1])
            self.assertGreater(row.expires_at, row.created_at)
            self.assertIsNone(row.revoked_at)
        self.assertEqual(self.client.post(V1 + "/auth/register", json={}).status_code, 404)

    def test_invalid_unknown_inactive_and_missing_credentials(self):
        self.provision("owner")
        inactive = self.provision("inactive")
        disable_user(self.db, inactive.username)
        denied = []
        for username, password in [("owner", issue_token()), ("unknown", PASSWORD), ("inactive", PASSWORD)]:
            denied.append(self.expect(self.client.post(V1 + "/auth/login", json={
                "username": username, "password": password,
            }), 401)["error"]["code"])
        self.assertEqual(denied, ["INVALID_LOGIN"] * 3)
        self.expect(self.client.get(V1 + "/plants"), 401)
        self.expect(self.client.get(V1 + "/auth/me", headers={"Authorization": f"Bearer {issue_token()}"}), 401)

    def test_expiry_logout_and_account_revocation(self):
        owner = self.provision("owner")
        headers = self.login("owner")
        with self.db.session(write=True) as session:
            session.execute(update(AuthSession).values(expires_at=utc_text(datetime.now(UTC) - timedelta(seconds=1))))
        self.expect(self.client.get(V1 + "/auth/me", headers=headers), 401)
        current = self.login("owner")
        other_session = self.login("owner")
        self.expect(self.client.post(V1 + "/auth/logout", headers=current), 204)
        self.expect(self.client.get(V1 + "/auth/me", headers=current), 401)
        self.expect(self.client.get(V1 + "/auth/me", headers=other_session), 200)
        disable_user(self.db, owner.username)
        self.expect(self.client.get(V1 + "/auth/me", headers=other_session), 401)
        with self.db.session() as session:
            self.assertEqual(len(session.scalars(select(AuthSession).where(AuthSession.revoked_at.is_not(None))).all()), 3)

    def test_username_login_throttle_and_window_reset(self):
        self.provision("owner")
        for _ in range(5):
            self.expect(self.client.post(V1 + "/auth/login", json={"username": "owner", "password": issue_token()}), 401)
        response = self.client.post(V1 + "/auth/login", json={"username": "owner", "password": PASSWORD})
        self.expect(response, 429)
        self.assertGreater(int(response.headers["Retry-After"]), 0)
        with self.db.session(write=True) as session:
            session.connection().exec_driver_sql(
                "UPDATE login_limits SET resets_at = ?", (utc_text(datetime.now(UTC) - timedelta(seconds=1)),)
            )
        self.login("owner")

    def test_address_login_throttle_counts_distinct_names(self):
        for index in range(25):
            response = self.client.post(V1 + "/auth/login", json={"username": f"unknown-{index}", "password": PASSWORD})
            self.expect(response, 401)
        self.expect(self.client.post(V1 + "/auth/login", json={"username": "another-name", "password": PASSWORD}), 429)


class PlantDeviceTests(ApiCase):
    def test_plant_create_read_list_patch_and_field_bounds(self):
        owner = self.owner()
        a = self.create_plant(owner)
        b = self.create_plant(owner, "Plant dua")
        self.assertEqual(a["species"], "Cabai Rawit")
        self.assertEqual([item["id"] for item in self.expect(self.client.get(V1 + "/plants", headers=owner), 200)],
                         [a["id"], b["id"]])
        url = V1 + f"/plants/{a['id']}"
        self.assertEqual(self.expect(self.client.get(url, headers=owner), 200)["name"], a["name"])
        edited = self.expect(self.client.patch(url, json={"name": "Edited", "description": "fixture"}, headers=owner), 200)
        self.assertEqual((edited["name"], edited["description"]), ("Edited", "fixture"))
        self.expect(self.client.patch(url, json={"description": None}, headers=owner), 200)
        for payload in ({"name": " "}, {"name": "a" * 101}, {"name": "Cabai", "owner_id": 1}):
            self.expect(self.client.post(V1 + "/plants", json=payload, headers=owner), 422)
        for patch_data in ({}, {"name": None}, {"is_active": True}):
            self.expect(self.client.patch(url, json=patch_data, headers=owner), 422)

    def test_object_ownership_across_users_plants_devices_and_readings(self):
        owner = self.owner("alice")
        outsider = self.owner("bob")
        plant = self.create_plant(owner)
        foreign = self.create_plant(outsider)
        device = self.device(owner, plant)
        plant_url = V1 + f"/plants/{plant['id']}"
        device_url = V1 + f"/devices/{device['id']}"
        for method, url, payload in (
            ("GET", plant_url, None), ("PATCH", plant_url, {"name": "Denied"}), ("DELETE", plant_url, None),
            ("GET", plant_url + "/latest", None), ("GET", plant_url + "/readings", None),
            ("GET", device_url, None), ("PATCH", device_url, {"device_name": "Denied"}),
            ("POST", device_url + "/rotate-credential", None), ("POST", device_url + "/deactivate", None),
            ("DELETE", device_url, None),
        ):
            with self.subTest(method=method, path=url):
                self.expect(self.client.request(method, url, headers=outsider, json=payload), 404)
        self.assertEqual(len(self.expect(self.client.get(V1 + "/plants", headers=outsider), 200)), 1)
        self.assertEqual(self.expect(self.client.get(V1 + "/devices", headers=outsider), 200), [])
        self.expect(self.client.post(V1 + "/devices", headers=outsider, json={
            "plant_id": plant["id"], "device_identifier": "bogus-device", "device_name": "Fixture",
            "device_kind": "VIRTUAL",
        }), 404)
        self.expect(self.client.patch(device_url, headers=owner, json={"plant_id": foreign["id"]}), 404)

    def test_device_one_time_credential_association_and_mode(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        self.assertEqual(device["plant_id"], plant["id"])
        self.assertEqual(len(device["device_token"]), 43)
        with self.db.session() as session:
            stored = session.get(Device, device["id"])
            self.assertEqual(len(stored.credential_hash), 64)
            self.assertNotEqual(stored.credential_hash, device["device_token"])
        get_result = self.expect(self.client.get(V1 + f"/devices/{device['id']}", headers=owner), 200)
        self.assertNotIn("device_token", get_result)
        self.assertNotIn("credential_hash", get_result)
        devices = self.expect(self.client.get(V1 + "/devices", headers=owner), 200)
        self.assertEqual(devices, [get_result])
        payload = {"plant_id": plant["id"], "device_identifier": device["device_identifier"],
                   "device_name": "Fixture", "device_kind": "VIRTUAL"}
        self.expect(self.client.post(V1 + "/devices", headers=owner, json=payload), 409)
        self.expect(self.client.post(V1 + "/devices", headers=owner, json={**payload, "device_kind": "PHYSICAL"}), 403)
        self.expect(self.client.post(V1 + "/devices", headers=owner, json={**payload, "plant_id": 999}), 404)
        self.expect(self.client.patch(V1 + f"/devices/{device['id']}", headers=owner, json={"device_name": "Renamed"}), 200)

    def test_rotation_deactivation_and_device_vs_user_credentials(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        url = V1 + f"/devices/{device['id']}"
        sample = reading()
        self.expect(self.client.post(V1 + "/readings", headers=owner, json=sample), 401)
        self.expect(self.client.post(V1 + "/readings", json=sample, headers={
            "X-Device-Token": owner["Authorization"].split()[1],
        }), 401)
        self.expect(self.client.post(V1 + "/readings", json=sample, headers={"X-Device-Token": issue_token()}), 401)
        other_device = self.device(owner, plant, "other-device")
        self.assertNotEqual(other_device["device_token"], device["device_token"])
        self.expect(self.send(other_device, sample), 403)
        self.expect(self.send(device, sample), 201)
        rotation = self.client.post(url + "/rotate-credential", headers=owner)
        updated = self.expect(rotation, 200)
        self.assertEqual(rotation.headers["Cache-Control"], "no-store")
        self.assertNotEqual(device["device_token"], updated["device_token"])
        self.expect(self.send(device, sample), 401)
        self.expect(self.send(updated, sample), 200)
        self.expect(self.client.post(url + "/deactivate", headers=owner), 204)
        self.expect(self.send(updated, sample), 401)
        self.expect(self.client.post(url + "/rotate-credential", headers=owner), 409)

    def test_deactivate_plant_preserves_history_and_revokes_device(self):
        owner = self.owner()
        plant = self.create_plant(owner)
        device = self.device(owner, plant)
        initial = self.expect(self.send(device, reading()), 201)
        url = V1 + f"/plants/{plant['id']}"
        self.expect(self.client.delete(url, headers=owner), 204)
        self.expect(self.client.delete(url, headers=owner), 204)
        self.assertFalse(self.expect(self.client.get(url, headers=owner), 200)["is_active"])
        history = self.expect(self.client.get(url + "/readings", headers=owner), 200)
        self.assertEqual(history["items"], [initial])
        self.expect(self.send(device, reading()), 401)
