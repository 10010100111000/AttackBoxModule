#!/usr/bin/env python3
"""Create the Mailroom lab KeePass database from runtime-generated lab credentials."""
import os
from pathlib import Path
from pykeepass import create_database

DATABASE = Path("/home/matthew/personal.kdbx")


def required(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit("Missing required runtime setting: " + name)
    return value


def main() -> None:
    master = required("MAILROOM_KEEPASS_MASTER")
    root_password = required("MAILROOM_ROOT_PASSWORD")
    matthew_password = required("MAILROOM_MATTHEW_PASSWORD")
    gitea_password = required("MAILROOM_GITEA_ADMIN_PASSWORD")

    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    if DATABASE.exists():
        raise SystemExit("Refusing to overwrite an existing KeePass database")

    database = create_database(str(DATABASE), password=master, version=3.1)
    group = database.add_group(database.root_group, "Root")
    database.add_entry(group, "food account", "matthew", "door.dash.local")
    database.add_entry(group, "Gitea Admin account", "administrator", gitea_password)
    database.add_entry(group, "My Gitea Account", "matthew", matthew_password)
    database.add_entry(group, "root acc", "root", root_password)
    database.save()
    os.chmod(DATABASE, 0o600)
    print("Mailroom KeePass database initialized")


if __name__ == "__main__":
    main()
