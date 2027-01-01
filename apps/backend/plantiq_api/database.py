"""SQLite sessions and forward-only, transactional schema migration."""
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import UTC, datetime
import hashlib
from pathlib import Path
import re
import sqlite3

from sqlalchemy import event
from sqlalchemy.engine import Connection, Engine, URL, create_engine
from sqlalchemy.orm import Session, sessionmaker

from .config import Settings

MIGRATION_DIR = Path(__file__).resolve().parents[1] / "migrations"


def utc_text(value: datetime) -> str:
    return value.astimezone(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")


def migration_files() -> list[Path]:
    paths = sorted(MIGRATION_DIR.glob("*.sql"))
    if not paths or any(not re.fullmatch(rf"{version:04d}_[a-z0-9_]+\.sql", path.name)
                        for version, path in enumerate(paths, start=1)):
        raise ValueError("Migration files must form a continuous version history")
    return paths


def apply_sql(connection: Connection, sql: str) -> None:
    statement = ""
    for line in sql.splitlines(keepends=True):
        statement += line
        if sqlite3.complete_statement(statement):
            connection.exec_driver_sql(statement)
            statement = ""
    if statement.strip():
        raise ValueError("Incomplete migration statement")


class Database:
    def __init__(self, settings: Settings) -> None:
        self.path = settings.database_path
        self.mode = settings.app_mode.value
        self.engine: Engine = create_engine(
            URL.create("sqlite+pysqlite", database=str(self.path)),
            hide_parameters=True,
        )
        event.listen(self.engine, "connect", self._set_sqlite_pragmas)
        self.sessions = sessionmaker(self.engine, expire_on_commit=False, info={"settings": settings})

    @staticmethod
    def _set_sqlite_pragmas(connection: sqlite3.Connection, _record: object) -> None:
        with closing(connection.cursor()) as cursor:
            cursor.execute("PRAGMA foreign_keys = ON")
            cursor.execute("PRAGMA busy_timeout = 5000")

    @contextmanager
    def session(self, *, write: bool = False) -> Iterator[Session]:
        with self.sessions() as session:
            if write:
                # Reserve SQLite's writer before any read-check-write sequence.
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            yield session
            if write:
                session.commit()

    def require_current(self) -> None:
        if not self.path.is_file():
            raise ValueError("Database is not initialized. Run the local migrate command.")
        with self.engine.connect() as connection:
            applied = self._applied(connection, create=False)
            expected = self._migration_sources()
            self._check_history(applied, expected)
            if len(applied) != len(expected):
                raise ValueError("Database migration is pending. Run the local migrate command.")

    def migrate(self) -> int:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        expected = self._migration_sources()
        with self.engine.connect() as connection:
            sqlite = connection.connection.driver_connection
            # SQLite's documented table-rebuild procedure requires foreign keys
            # disabled before BEGIN. Existing references are validated before commit.
            sqlite.execute("PRAGMA foreign_keys = OFF")
            try:
                with connection.begin():
                    connection.exec_driver_sql("BEGIN IMMEDIATE")
                    applied = self._applied(connection, create=True)
                    self._check_history(applied, expected)
                    pending = expected[len(applied):]
                    for version, name, digest, sql in pending:
                        apply_sql(connection, sql)
                        connection.exec_driver_sql(
                            "INSERT INTO schema_migrations VALUES (?, ?, ?, ?)",
                            (version, name, digest, utc_text(datetime.now(UTC))),
                        )
                    if pending:
                        if connection.exec_driver_sql("PRAGMA foreign_key_check").first() is not None:
                            raise ValueError("Migration left an invalid foreign key.")
                        if connection.exec_driver_sql("PRAGMA integrity_check").scalar() != "ok":
                            raise ValueError("Migration failed SQLite integrity check.")
            finally:
                sqlite.execute("PRAGMA foreign_keys = ON")
        return len(expected)

    def _applied(self, connection: Connection, *, create: bool) -> list[tuple[int, str, str]]:
        tables = set(connection.exec_driver_sql(
            "SELECT name FROM sqlite_schema WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).scalars())
        if not tables and create:
            connection.exec_driver_sql(
                "CREATE TABLE database_identity (id INTEGER PRIMARY KEY CHECK (id = 1), "
                "mode TEXT NOT NULL CHECK (mode IN ('SIMULATION', 'REAL')))"
            )
            connection.exec_driver_sql("INSERT INTO database_identity VALUES (1, ?)", (self.mode,))
            connection.exec_driver_sql(
                "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
                "sha256 TEXT NOT NULL, applied_at TEXT NOT NULL)"
            )
            return []
        if not {"database_identity", "schema_migrations"} <= tables:
            raise ValueError("Database has no PlantIQ mode identity or migration history")
        mode = connection.exec_driver_sql("SELECT mode FROM database_identity WHERE id = 1").scalar_one_or_none()
        if mode != self.mode:
            raise ValueError("Database belongs to a different application mode")
        return [tuple(row) for row in connection.exec_driver_sql(
            "SELECT version, name, sha256 FROM schema_migrations ORDER BY version"
        )]

    @staticmethod
    def _migration_sources() -> list[tuple[int, str, str, str]]:
        sources = []
        for version, path in enumerate(migration_files(), start=1):
            sql = path.read_text(encoding="utf-8")
            # read_text normalizes repository line endings across platforms.
            sources.append((version, path.name, hashlib.sha256(sql.encode()).hexdigest(), sql))
        return sources

    @staticmethod
    def _check_history(applied: list[tuple[int, str, str]],
                       expected: list[tuple[int, str, str, str]]) -> None:
        if applied != [item[:3] for item in expected[:len(applied)]]:
            raise ValueError("Database migration history does not match the installed migrations")
