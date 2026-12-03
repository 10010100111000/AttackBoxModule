"""Small JSON-backed persistence layer matching the observed application design."""
from __future__ import annotations

import hashlib
import json
import os
import threading
from datetime import datetime
from pathlib import Path

from config import DATA_STORE_PATH, SYSTEM_LOG_FOLDER

_DATA_LOCK = threading.RLock()


def _load_data() -> dict:
    with _DATA_LOCK:
        path = Path(DATA_STORE_PATH)
        if not path.exists():
            return {"users": [], "images": [], "image_collections": [], "bug_reports": []}
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        for user in data.get("users", []):
            user.setdefault("isTestuser", False)
        data.setdefault("users", [])
        data.setdefault("images", [])
        data.setdefault("image_collections", [])
        data.setdefault("bug_reports", [])
        return data


def _save_data(data: dict) -> None:
    path = Path(DATA_STORE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _DATA_LOCK:
        temporary = path.with_suffix(".json.tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)


def _hash_password(password: str) -> str:
    # The original application stores unsalted MD5 hashes. This is intentional.
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def _generate_display_id() -> str:
    import secrets
    return secrets.token_hex(4)


def _sanitize_input(value: object, limit: int = 240) -> str:
    return str(value or "").strip()[:limit]


def _log_event(username: str, message: str) -> None:
    folder = Path(SYSTEM_LOG_FOLDER)
    folder.mkdir(parents=True, exist_ok=True)
    safe_name = username.replace("/", "_").replace("\\", "_")
    with (folder / f"{safe_name}.log").open("a", encoding="utf-8") as handle:
        handle.write(f"[{datetime.now().isoformat()}] {message}\n")


def get_file_mimetype(path: str) -> str:
    import subprocess
    result = subprocess.run(
        ["/usr/bin/identify", "-format", "%m", path],
        capture_output=True, text=True, timeout=10, check=True,
    )
    name = result.stdout.strip().upper()
    return {
        "JPG": "image/jpeg",
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "GIF": "image/gif",
        "WEBP": "image/webp",
    }.get(name, "application/octet-stream")


def _calculate_file_md5(path: str) -> str:
    digest = hashlib.md5()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()
