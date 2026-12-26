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
    ROOT / "challenges/code/Code.md": ("user", "root"),
    ROOT / "challenges/code-editor/Code Editor.md": ("user",),
    ROOT / "challenges/code-night-shift/Night Shift.md": ("user", "root"),
}

def fresh():
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="verify existing files without writing or generating Flags")
    args = parser.parse_args()
    v = args.version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", v):
        raise SystemExit("Version must be x.y.z")
    path = FLAGS / "releases" / (v + ".json")
    if not args.check:
        path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        data = json.loads(path.read_text())
        flags = data.get("flags", {})
        if data.get("version") != v:
            raise SystemExit("Manifest version mismatch")
    elif args.check:
        raise SystemExit("Missing immutable Code release: " + str(path.relative_to(ROOT)))
    else:
        flags = {"user": fresh(), "root": fresh()}
        while flags["user"] == flags["root"]:
            flags["root"] = fresh()
        path.write_text(json.dumps({"version": v, "flags": flags}, indent=2) + "\n")
    if set(flags) != {"user", "root"} or len(set(flags.values())) != 2 or any(not isinstance(s, str) or not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", s) for s in flags.values()):
        raise SystemExit("Invalid versioned flags")
    for name, value in flags.items():
        seed = FLAGS / (name + ".txt")
        if args.check:
            if not seed.is_file() or seed.read_text() != value + "\n":
                raise SystemExit("Code image seed mismatch: " + name)
        else:
            seed.write_text(value + "\n")
    for file, names in PATHS.items():
        content = file.read_text()
        if not re.search(r"(?m)^lab: code$", content):
            raise SystemExit("Missing binding: " + str(file))
        matches = re.findall(r'(?m)^answer: "[^"]+"$', content)
        if len(matches) != len(names):
            raise SystemExit("Wrong quiz count: " + str(file))
        iterator = iter(names)
        updated = re.sub(r'(?m)^answer: "[^"]+"$', lambda _: 'answer: "' + flags[next(iterator)] + '"', content)
        if args.check:
            if updated != content:
                raise SystemExit("Code Challenge answers do not match the release: " + str(file.relative_to(ROOT)))
        else:
            file.write_text(updated)
    print("Code", v, "verified" if args.check else "synchronized", "two image seeds and three Challenges")

if __name__ == "__main__":
    main()
