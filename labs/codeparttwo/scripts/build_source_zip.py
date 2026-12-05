#!/usr/bin/env python3
"""Build the application's source download without leaking runtime seed data."""
from pathlib import Path
import sqlite3
import tempfile
import zipfile

APP = Path("/home/app/app")
OUTPUT = APP / "static" / "app.zip"
INCLUDE = (
    "app.py",
    "requirements.txt",
    "templates/index.html",
    "templates/register.html",
    "templates/login.html",
    "templates/dashboard.html",
    "static/css/styles.css",
    "static/js/script.js",
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix="codeparttwo-source-") as temporary:
    root = Path(temporary) / "app"
    for relative in INCLUDE:
        source = APP / relative
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes())

    # The original downloadable archive contained an empty instance database.
    # Never copy the live target DB (which contains the Marco verifier) into it.
    instance = root / "instance"
    instance.mkdir(parents=True, exist_ok=True)
    sqlite3.connect(instance / "users.db").close()

    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source in sorted(root.rglob("*")):
            if source.is_file():
                archive.write(source, source.relative_to(Path(temporary)))

