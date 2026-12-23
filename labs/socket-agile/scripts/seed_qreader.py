#!/usr/bin/python3
from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path("/var/lib/qreader/qreader.db")

# The MD5 value is retained from the original Socket database. In this
# combined target it is deliberately reused for the Superpass QA account.
QA_PASSWORD_HASH = "0c090c365fa0559b151a43e0fea39710"


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS versions (
                id INTEGER PRIMARY KEY,
                version TEXT NOT NULL,
                released_date TEXT NOT NULL,
                downloads INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                email TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY,
                site TEXT NOT NULL,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL
            );
            DELETE FROM versions;
            DELETE FROM users;
            DELETE FROM passwords;
            """
        )
        db.execute(
            "INSERT INTO versions (id, version, released_date, downloads) VALUES (?, ?, ?, ?)",
            (2, "0.0.2", "26/09/2022", 720),
        )
        db.execute(
            "INSERT INTO users (id, username, email) VALUES (?, ?, ?)",
            (1, "admin", "admin@qreader.ttp"),
        )
        db.execute(
            "INSERT INTO passwords (id, site, username, password_hash) VALUES (?, ?, ?, ?)",
            (1, "Superpass QA", "qa", QA_PASSWORD_HASH),
        )
        db.commit()


if __name__ == "__main__":
    main()
