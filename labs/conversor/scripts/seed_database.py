#!/usr/bin/env python3
import sqlite3
from pathlib import Path

root = Path("/var/www/conversor.htb")
database = root / "instance" / "users.db"
database.parent.mkdir(parents=True, exist_ok=True)
with sqlite3.connect(database) as connection:
    connection.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS files (id TEXT PRIMARY KEY, user_id INTEGER, filename TEXT, FOREIGN KEY(user_id) REFERENCES users(id))"
    )
    # This is the original account hash recovered from public machine analysis.
    connection.execute(
        "INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'fismathack', '5b5c3ac3a1c897c94caad48e6c71fdec')"
    )
