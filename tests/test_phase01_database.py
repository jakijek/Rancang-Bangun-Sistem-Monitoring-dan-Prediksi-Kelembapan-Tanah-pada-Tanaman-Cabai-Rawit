"""Configuration, transactional migrations and SQLite integrity checks."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from phase01_support import PASSWORD, temporary_settings
from plantiq_api.config import Mode, Settings, default_db
from plantiq_api.database import Database
from plantiq_api.main import create_app
from plantiq_api.models import User
from plantiq_api.schemas import ProvisionUser
from plantiq_api.security import issue_token, provision_user


class ConfigurationTests(TestCase):
    def test_default_simulation_and_loaded_environment(self):
        default = Settings.from_env({})
        self.assertEqual(default.app_mode, Mode.SIMULATION)
        self.assertEqual(default.database_path, default_db(Mode.SIMULATION))
        self.assertEqual(default.device_stale_after_seconds, 600)
        settings = Settings.from_env({
            "APP_NAME": "PlantIQ Test", "APP_PORT": "8123", "TOKEN_EXPIRY": "100",
            "DEVICE_STALE_AFTER_SECONDS": "45", "DISPLAY_TIMEZONE": "UTC",
            "ALLOWED_ORIGINS": "http://localhost:4321, https://example.invalid", "LOG_LEVEL": "warning",
        })
        self.assertEqual((settings.app_name, settings.app_port, settings.token_expiry), ("PlantIQ Test", 8123, 100))
        self.assertEqual((settings.device_stale_after_seconds, settings.display_timezone, settings.log_level),
                         (45, "UTC", "warning"))
        self.assertEqual(settings.allowed_origins, ("http://localhost:4321", "https://example.invalid"))

    def test_real_config_requires_isolation_and_secret(self):
        with TemporaryDirectory() as directory:
            real = temporary_settings(directory, Mode.REAL)
            self.assertEqual((real.app_mode.value, real.app_mode.source), ("REAL", "REAL"))
            self.assertNotEqual(real.database_path, temporary_settings(directory).database_path)
            for values in (
                {"APP_MODE": "real"}, {"APP_MODE": "SIMULASI"}, {"APP_MODE": "REAL"},
                {"APP_MODE": "REAL", "DATABASE_URL": real.database_url, "APP_SECRET": "short"},
                {"APP_MODE": "REAL", "DATABASE_URL": real.database_url, "APP_SECRET": issue_token(),
                 "ALLOWED_ORIGINS": "http://localhost:3000"},
                {"APP_MODE": "REAL", "DATABASE_URL": "sqlite:///data/plantiq_simulation.sqlite3",
                 "APP_SECRET": issue_token()},
                {"APP_MODE": "SIMULATION", "DATABASE_URL": "sqlite:///data/plantiq_real.sqlite3"},
                {"APP_HOST": "0.0.0.0"}, {"ALLOWED_ORIGINS": "*"},
                {"ALLOWED_ORIGINS": "https://other.invalid/path"}, {"DATABASE_URL": "sqlite:///:memory:"},
                {"DATABASE_URL": "sqlite:///fake.sqlite3?mode=memory"}, {"DISPLAY_TIMEZONE": "no_such_timezone"},
            ):
                with self.subTest(keys=list(values)):
                    with self.assertRaises(ValueError):
                        Settings.from_env(values)

    def test_invalid_config_errors_hide_input_values(self):
        fixture = issue_token()
        with self.assertRaises(ValueError) as error:
            Settings.from_env({"DATABASE_URL": f"postgresql://example:{fixture}@localhost/db"})
        self.assertNotIn(fixture, str(error.exception))


class MigrationTests(TestCase):
    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory(prefix="plantiq-migration-"))
        self.settings = temporary_settings(self.directory)
        self.db = Database(self.settings)
        self.addCleanup(self.db.engine.dispose)

    def test_fresh_migration_foreign_keys_indexes_and_rerun(self):
        self.assertFalse(self.settings.database_path.exists())
        self.assertEqual(self.db.migrate(), 6)
        with self.db.engine.connect() as conn:
            self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_keys").scalar_one(), 1)
            self.assertEqual(conn.exec_driver_sql("SELECT mode FROM database_identity").scalar_one(), "SIMULATION")
            tables = set(conn.exec_driver_sql("SELECT name FROM sqlite_schema WHERE type = 'table'").scalars())
            self.assertEqual(tables, {"database_identity", "schema_migrations", "users", "auth_sessions",
                                      "login_limits", "plants", "devices", "sensor_readings", "threshold_settings",
                                      "predictions", "prediction_jobs", "watering_logs", "alert_episodes",
                                      "notification_events", "delivery_preferences", "delivery_outbox",
                                      "telegram_bindings", "telegram_link_tokens", "telegram_update_receipts",
                                      "telegram_actions", "telegram_dispatches", "device_notification_state",
                                      "mobile_installations", "mobile_watering", "mobile_notification_read",
                                      "android_dispatches"})
            indexes = {row[1] for row in conn.exec_driver_sql("PRAGMA index_list(sensor_readings)")}
            self.assertTrue({"ix_readings_plant_time", "ix_readings_device_time",
                             "ix_readings_plant_quality_time", "ix_readings_plant_received"} <= indexes)
            self.assertEqual(conn.exec_driver_sql("PRAGMA foreign_key_check").all(), [])
            migration = conn.exec_driver_sql("SELECT * FROM schema_migrations ORDER BY version").all()
            self.assertEqual([row[0] for row in migration], [1, 2, 3, 4, 5, 6])
        self.assertEqual(self.db.migrate(), 6)
        with self.db.engine.connect() as conn:
            self.assertEqual(conn.exec_driver_sql("SELECT * FROM schema_migrations ORDER BY version").all(), migration)
        self.db.require_current()

    def test_migration_failure_rolls_back_ddl_and_identity(self):
        sql_dir = Path(self.directory) / "broken-migrations"
        sql_dir.mkdir()
        (sql_dir / "0001_invalid.sql").write_text("CREATE TABLE sample (id INTEGER);\nINVALID SYNTAX;\n", encoding="utf-8")
        from sqlalchemy.exc import OperationalError
        with patch("plantiq_api.database.MIGRATION_DIR", sql_dir), self.assertRaises(OperationalError):
            self.db.migrate()
        with self.db.engine.connect() as conn:
            self.assertEqual(conn.exec_driver_sql("SELECT name FROM sqlite_schema").all(), [])

    def test_foreign_key_and_unique_rollback(self):
        self.db.migrate()
        user = ProvisionUser(username="fixture", password=PASSWORD, display_name="Fixture")
        provision_user(self.db, user)
        with self.assertRaises(IntegrityError), self.db.session(write=True) as session:
            session.connection().exec_driver_sql(
                "INSERT INTO users(username,password_hash,display_name,is_active,created_at,updated_at) "
                "VALUES ('other','test fixture hash','Fixture',1,'fixture','fixture')"
            )
            session.connection().exec_driver_sql(
                "INSERT INTO plants(owner_id,name,species,is_active,created_at,updated_at) "
                "VALUES (9999, 'Foreign key fixture','Cabai',1,'fixture','fixture')"
            )
        with self.assertRaises(IntegrityError), self.db.session(write=True) as session:
            session.add(User(username=user.username, display_name="Duplicate", password_hash="fixture",
                             is_active=True, created_at="fixture", updated_at="fixture"))
        with self.db.engine.connect() as conn:
            self.assertEqual(list(conn.exec_driver_sql("SELECT username FROM users").scalars()), ["fixture"])
            self.assertEqual(conn.exec_driver_sql("SELECT count(*) FROM plants").scalar_one(), 0)

    def test_wrong_identity_and_foreign_database_are_untouched(self):
        with closing(sqlite3.connect(self.settings.database_path)) as conn, conn:
            conn.execute("CREATE TABLE user_data (value TEXT)")
            conn.execute("INSERT INTO user_data VALUES ('untouched')")
        before = self.settings.database_path.read_bytes()
        with self.assertRaisesRegex(ValueError, "no PlantIQ"):
            self.db.migrate()
        self.assertEqual(self.settings.database_path.read_bytes(), before)
        real = Database(temporary_settings(self.directory, Mode.REAL))
        self.addCleanup(real.engine.dispose)
        self.assertEqual(real.migrate(), 6)
        wrong_mode = Database(Settings(database_url=f"sqlite:///{real.path.as_posix()}"))
        self.addCleanup(wrong_mode.engine.dispose)
        real_before = real.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "different application mode"):
            wrong_mode.migrate()
        with self.assertRaisesRegex(ValueError, "different application mode"):
            wrong_mode.require_current()
        self.assertEqual(real.path.read_bytes(), real_before)

    def test_unmigrated_database_blocks_startup_without_creation(self):
        with self.assertRaisesRegex(ValueError, "not initialized"), TestClient(create_app(self.settings)):
            self.fail("API unexpectedly started without migrations")
        self.assertFalse(self.settings.database_path.exists())
