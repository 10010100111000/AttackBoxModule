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
