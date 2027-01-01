"""Local migration, user provisioning and development-server commands."""
import argparse
from getpass import GetPassWarning, getpass
import sys
import warnings

from pydantic import TypeAdapter, ValidationError
from sqlalchemy.exc import SQLAlchemyError
import uvicorn

from .config import Settings
from .database import Database
from .errors import ApiError
from .main import create_app
from .schemas import ProvisionUser, Username
from .security import disable_user, provision_user


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("migrate", help="Apply pending migrations to the configured mode.")
    create = commands.add_parser("create-user", help="Provision a user with a non-echoed password prompt.")
    create.add_argument("--username", required=True)
    create.add_argument("--display-name", required=True)
    disable = commands.add_parser("disable-user", help="Disable a local user and revoke their sessions.")
    disable.add_argument("--username", required=True)
    commands.add_parser("serve", help="Start the configured Phase 01 API.")
    commands.add_parser("telegram", help="Run the configured Telegram polling and delivery worker.")
    commands.add_parser("android-push", help="Run the Android notification worker.")
    args = parser.parse_args()

    try:
        settings = Settings.from_env()
        if args.command == "serve":
            uvicorn.run(create_app(settings), host=settings.app_host, port=settings.app_port,
                        log_level=settings.log_level, access_log=False, proxy_headers=False)
            return 0

        database = Database(settings)
        try:
            if args.command == "migrate":
                version = database.migrate()
                print(f"{settings.app_mode.value} schema version {version:04d}.")
            elif args.command == "telegram":
                from .telegram_worker import run
                database.require_current()
                return run(database, settings)
            elif args.command == "android-push":
                from .android_push import run
                database.require_current()
                return run(database, settings)
            else:
                database.require_current()
                username = TypeAdapter(Username).validate_python(args.username)
                if args.command == "create-user":
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", GetPassWarning)
                        password = getpass("Password: ")
                        confirmation = getpass("Confirm password: ")
                    if password != confirmation:
                        raise ValueError("Passwords do not match.")
                    provision_user(database, ProvisionUser(
                        username=username, password=password, display_name=args.display_name,
                    ))
                    print("User provisioned.")
                else:
                    disable_user(database, username)
                    print("User disabled.")
        finally:
            database.engine.dispose()
    except GetPassWarning:
        print("A terminal with hidden password input is required.", file=sys.stderr)
        return 1
    except ValidationError:
        print("Check the username, display name, and 12–256 character password.", file=sys.stderr)
        return 1
    except (ValueError, ApiError) as exc:
        print(exc.message if isinstance(exc, ApiError) else str(exc), file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("Operation cancelled.", file=sys.stderr)
        return 1
    except (OSError, SQLAlchemyError):
        print("Database operation failed. Check the local mode, file permissions and migration status.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
