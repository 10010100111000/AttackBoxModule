#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = json.loads((ROOT / "labs/cctv/flags/releases/1.0.0.json").read_text())
SOURCE = json.loads((ROOT / "labs/cctv/source-lock.json").read_text())
FLAGS = {item["id"]: item["value"] for item in MANIFEST["flags"]}
EXPECTED = {
    "web": "TTP{cctv_web_monitor_notes_8e4d6f2a}",
    "user": "TTP{cctv_sa_mark_user_39a7b5c1}",
    "root": "TTP{cctv_motion_root_6d2f9a41}",
}
CHALLENGES = {
    "challenges/cctv-web/Monitoring Console.md": ("Web Security", ["Web", "SQLi"], ["web"]),
    "challenges/cctv-user/Staff Access.md": ("Linux Fundamentals", ["PCAP Analysis", "Password Cracking", "Credential Reuse"], ["user"]),
    "challenges/cctv/Control Room.md": ("Linux Privilege Escalation", ["SQLi", "PCAP Analysis", "Password Cracking", "Credential Reuse", "Command Injection"], ["web", "user", "root"]),
}

assert MANIFEST["lab"] == "cctv" and MANIFEST["version"] == "1.0.0"
assert FLAGS == EXPECTED, f"Flag manifest mismatch: {FLAGS!r}"
assert (ROOT / "labs/cctv/flags/user.txt").read_text().strip() == FLAGS["user"]
assert (ROOT / "labs/cctv/flags/root.txt").read_text().strip() == FLAGS["root"]
assert SOURCE["lab"] == "cctv"
assert SOURCE["components"]["zoneminder"]["version"] == "1.37.63"
assert SOURCE["components"]["motioneye"]["version"] == "0.43.1b4"
assert SOURCE["components"]["motion"]["version"] == "4.7.1"

for relative, (category, expected_tags, expected_flags) in CHALLENGES.items():
    path = ROOT / relative
    text = path.read_text(encoding="utf-8")
    front = re.match(r"(?s)^---\s*\n(.*?)\n---\s*\n", text)
    assert front, f"{relative}: missing YAML front matter"
    metadata = front.group(1)
    assert re.search(r"(?m)^category:\s*" + re.escape(category) + r"\s*$", metadata), relative
    assert re.search(r"(?m)^lab:\s*cctv\s*$", metadata), relative
    tags = re.findall(r"(?m)^  - (.+)$", metadata)
    assert tags == expected_tags, f"{relative}: unexpected tags {tags!r}"
    assert "cctv.ttp" in text, f"{relative}: missing required initial hostname"
    assert "\\`" not in text, f"{relative}: escaped Markdown code delimiters"
    blocks = re.findall(r"(?ms)^~~~quiz\s*\n(.*?)^~~~\s*$", text)
    flag_answers = [
        re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block).group(1)
        for block in blocks
        if re.search(r"(?m)^kind:\s*flag\s*$", block)
    ]
    assert flag_answers == [FLAGS[name] for name in expected_flags], (relative, flag_answers)
    assert all(re.fullmatch(r"TTP\{[a-z0-9_]+\}", value) for value in flag_answers)

seed_sql = (ROOT / "labs/cctv/scripts/seed-zone-minder.sql").read_text()
assert FLAGS["web"] in seed_sql
assert "$2y$10$cmytVWFRnt1XfqsItsJRVe/ApxWxcIFQcURnm5N.rhlULwM0jrtbm" in seed_sql
assert "$2y$10$t5z8uIT.n9uCdHCNidcLf.39T1Ui9nrlCkdXrzJMnJgkTiAvRUM8m" in seed_sql
assert "StateId, Name, Cause" in seed_sql and "  1,\n  1,\n  'Archived maintenance review'" in seed_sql
assert "Archived" in seed_sql
assert "Migration Review" in seed_sql and "INSERT INTO Events_Tags" in seed_sql
entrypoint = (ROOT / "labs/cctv/scripts/entrypoint.sh").read_text()
assert "-m 0600 /opt/cctv/flags/user.txt" in entrypoint
assert "-m 0400 /opt/cctv/flags/root.txt" in entrypoint
dockerfile = (ROOT / "labs/cctv/Dockerfile").read_text()
assert "ZM_COMMIT=a24fbe4574b42804167fc9686d7d96d8091c67f0" in dockerfile
assert "MOTIONEYE_COMMIT=616a5b198f77f97a08f2f2b954dcb1c0428431fb" in dockerfile
assert "MOTION_SHA256=c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd" in dockerfile
seed_motion = (ROOT / "labs/cctv/scripts/seed-motioneye.py").read_text()
assert '"picture_output": False' in seed_motion
assert '"snapshot_filename": "%Y-%m-%d-%H-%M-%S"' in seed_motion
assert "setcap cap_net_raw=eip /usr/bin/tcpdump" in dockerfile

print("CCTV source locks, Flags, Challenge contracts and build invariants: PASS")
