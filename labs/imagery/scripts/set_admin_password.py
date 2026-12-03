#!/usr/bin/env python3
"""Set the ephemeral reviewer password hash without storing its plaintext in db.json."""
import hashlib
import json
import sys
from pathlib import Path

database = Path("/home/web/web/db.json")
password = sys.argv[1]
data = json.loads(database.read_text(encoding="utf-8"))
admin = next(user for user in data["users"] if user["username"] == "admin@imagery.lab")
admin["password"] = hashlib.md5(password.encode("utf-8")).hexdigest()
database.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
