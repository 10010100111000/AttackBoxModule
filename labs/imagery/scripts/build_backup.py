#!/usr/bin/env python3
"""Create the historical pyAesCrypt backup from the recovered account database."""
from __future__ import annotations

import os
import tempfile
import zipfile
from pathlib import Path

import pyAesCrypt

source = Path("/opt/imagery/seed/backup-db.json")
destination = Path("/var/backup/web_20250806_120723.zip.aes")
destination.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as temporary:
    archive = Path(temporary) / "web_20250806_120723.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
        output.write(source, "db.json")
    pyAesCrypt.encryptFile(str(archive), str(destination), "bestfriends", 64 * 1024)
os.chmod(destination, 0o644)
