#!/usr/bin/python3
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/opt/socket-agile/flags")
manifest = json.loads((ROOT / "1.0.0.json").read_text(encoding="utf-8"))
for name in ("web", "user", "root"):
    value = (ROOT / f"{name}.txt").read_text(encoding="utf-8").strip()
    if value != manifest["flags"][name]:
        raise SystemExit(f"{name} flag does not match the release manifest")
    if re.fullmatch(r"TTP\{[a-z0-9]{16}\}", value) is None:
        raise SystemExit(f"{name} flag has an invalid format")
print("Socket Agile flag manifest: web/user/root match.")
