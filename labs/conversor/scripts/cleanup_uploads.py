#!/usr/bin/env python3
from pathlib import Path
import time

root = Path("/var/www/conversor.htb/uploads")
cutoff = time.time() - 3600
if root.exists():
    for item in root.iterdir():
        try:
            if item.is_file() and item.stat().st_mtime < cutoff:
                item.unlink()
        except FileNotFoundError:
            pass


# The original cleanup removed old report files but left their SQLite
# metadata, so logged-in users saw dead "View" links indefinitely.
# Reconcile only normal generated HTML rows; original XML/XSLT upload
# handling and cron execution semantics remain unchanged.
import sqlite3

db_path = Path("/var/www/conversor.htb/instance/users.db")
if db_path.is_file():
    with sqlite3.connect(db_path, timeout=10) as db:
        rows = db.execute("SELECT id, filename FROM files").fetchall()
        for report_id, filename in rows:
            if not (root / filename).is_file():
                db.execute("DELETE FROM files WHERE id = ?", (report_id,))
