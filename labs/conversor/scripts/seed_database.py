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
    # Deliberately weak MD5 seed. The password is a TryToPwn-created value,
    # not the original HTB credential; the offline-cracking learning objective
    # and SSH password-reuse boundary are retained.
    connection.execute(
        "INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'labuser', 'c3388fd8e494b53d1ed00cb5cafef74c')"
    )
