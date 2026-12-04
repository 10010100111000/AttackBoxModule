#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "labs/strutted/flags/releases/1.0.0.json"
EXPECTED = json.loads(MANIFEST.read_text(encoding="utf-8"))["flags"]


def docker_exec(*command):
    result = subprocess.run(
        ["docker", "exec", "strutted-ci", *command],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


actual = {
    "web": docker_exec(
        "sqlite3",
        "/var/lib/strutted/data/url_mappings.db",
        "SELECT CONFIG_VALUE FROM APP_CONFIG WHERE CONFIG_KEY = 'web_flag';",
    ),
    "user": docker_exec("cat", "/home/james/user.txt"),
    "root": docker_exec("cat", "/root/root.txt"),
}
if actual != EXPECTED:
    raise SystemExit("Container Flag values differ from immutable manifest")
print("Strutted container Flags match immutable release manifest: PASS")
