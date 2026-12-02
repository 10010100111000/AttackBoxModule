#!/usr/bin/env python3
"""Versioned Code image Flag seeds and synchronized Challenge answers."""
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/code/flags"
PATHS = {
    ROOT / "challenges/integrated/code/Code.md": ("user", "root"),
    ROOT / "challenges/code-execution/code-editor/python-editor.md": ("user",),
    ROOT / "challenges/linux-privilege-escalation/code-backup/backup-review.md": ("root",),
}

def fresh():
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    v = parser.parse_args().version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", v):
        raise SystemExit("Version must be x.y.z")
    path = FLAGS / "releases" / (v + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        data = json.loads(path.read_text())
        flags = data.get("flags", {})
        if data.get("version") != v:
            raise SystemExit("Manifest version mismatch")
    else:
        flags = {"user": fresh(), "root": fresh()}
        while flags["user"] == flags["root"]:
            flags["root"] = fresh()
        path.write_text(json.dumps({"version": v, "flags": flags}, indent=2) + "\n")
    if set(flags) != {"user", "root"} or len(set(flags.values())) != 2 or any(not isinstance(s, str) or not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", s) for s in flags.values()):
        raise SystemExit("Invalid versioned flags")
    for name, value in flags.items():
        (FLAGS / (name + ".txt")).write_text(value + "\n")
    for file, names in PATHS.items():
        content = file.read_text()
        if not re.search(r"(?m)^lab: code$", content):
            raise SystemExit("Missing binding: " + str(file))
        matches = re.findall(r'(?m)^answer: "[^"]+"$', content)
        if len(matches) != len(names):
            raise SystemExit("Wrong quiz count: " + str(file))
        iterator = iter(names)
        content = re.sub(r'(?m)^answer: "[^"]+"$', lambda _: 'answer: "' + flags[next(iterator)] + '"', content)
        file.write_text(content)
    print("Code", v, "two image seeds synchronized with three Challenges")

if __name__ == "__main__":
    main()
