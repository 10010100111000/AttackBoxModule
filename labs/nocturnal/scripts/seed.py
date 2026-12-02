#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import os
import sqlite3
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path("/var/www/nocturnal")
DB_DIR = Path("/var/www/nocturnal_database")
DB_PATH = DB_DIR / "nocturnal_database.db"
UPLOADS = ROOT / "uploads"
BACKUPS = ROOT / "backups"
FLAGS = Path("/opt/nocturnal/flags")
AMANDA_PASSWORD = "Nocturnal-Admin-2026!"
TOBIAS_PASSWORD = "QuietHarbor-2026!"

def md5(value: str) -> str:
    return hashlib.md5(value.encode("utf-8")).hexdigest()

def make_odt(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    paragraphs = "".join("<text:p>" + escape(line) + "</text:p>" for line in lines)
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'office:version="1.2"><office:body><office:text>'
        + paragraphs
        + "</office:text></office:body></office:document-content>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "mimetype",
            "application/vnd.oasis.opendocument.text",
            compress_type=zipfile.ZIP_STORED,
        )
        archive.writestr("content.xml", content)
        archive.writestr(
            "META-INF/manifest.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" '
            'manifest:version="1.2"><manifest:file-entry manifest:full-path="/" '
            'manifest:media-type="application/vnd.oasis.opendocument.text"/>'
            '</manifest:manifest>',
        )

def main() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS.mkdir(parents=True, exist_ok=True)
    BACKUPS.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)
    connection.executescript("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
    """)
    connection.executemany(
        "INSERT INTO users(username,password,role) VALUES(?,?,?)",
        [
            ("admin", md5("Reserved-Admin-Account-2026!"), "user"),
            ("amanda", md5(AMANDA_PASSWORD), "admin"),
            ("tobias", md5(TOBIAS_PASSWORD), "user"),
        ],
    )

    idor_flag = (FLAGS / "web-idor.txt").read_text(encoding="utf-8").strip()
    note = [
        "Nocturnal Shared Services - Internal Note",
        "To: Amanda",
        "Nocturnal has set the following temporary password for you: " + AMANDA_PASSWORD,
        "This password has been set for all our services.",
        "Please rotate it after the maintenance window.",
        "TryToPwn Web checkpoint: " + idor_flag,
    ]
    document_path = UPLOADS / "amanda" / "welcome.odt"
    make_odt(document_path, note)

    amanda_id = connection.execute(
        "SELECT id FROM users WHERE username='amanda'"
    ).fetchone()[0]
    connection.execute(
        "INSERT INTO files(user_id,filename,stored_path) VALUES(?,?,?)",
        (amanda_id, "welcome.odt", str(document_path)),
    )
    connection.commit()
    connection.close()

    env_path = ROOT / ".env"
    env_path.write_text(
        "APP_ENV=production\n"
        "DB_CONNECTION=sqlite\n"
        "DB_PATH=" + str(DB_PATH) + "\n"
        "UPLOAD_ROOT=" + str(UPLOADS) + "\n",
        encoding="utf-8",
    )

    os.chown(DB_DIR, 0, 33)
    os.chmod(DB_DIR, 0o770)
    os.chown(DB_PATH, 0, 33)
    os.chmod(DB_PATH, 0o660)
    os.chown(env_path, 0, 33)
    os.chmod(env_path, 0o640)
    os.chown(UPLOADS, 33, 33)
    os.chmod(UPLOADS, 0o750)
    os.chown(document_path.parent, 33, 33)
    os.chmod(document_path.parent, 0o750)
    os.chown(document_path, 33, 33)
    os.chmod(document_path, 0o640)
    os.chown(BACKUPS, 33, 33)
    os.chmod(BACKUPS, 0o770)

if __name__ == "__main__":
    main()
