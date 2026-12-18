#!/usr/bin/env python3
"""Create or reuse an immutable BoardLight Flag release; synchronize image seeds and Quiz."""
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/boardlight"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
WEB_CHALLENGE = ROOT / "challenges/boardlight-web/BoardLight Web.md"
USER_CHALLENGE = ROOT / "challenges/boardlight-user/BoardLight User.md"
ROOT_CHALLENGE = ROOT / "challenges/boardlight/BoardLight.md"
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
LOCATIONS = {
    "web": "/var/lib/boardlight/web.txt",
    "user": "/home/larissa/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "web": "root:www-data 0640",
    "user": "larissa:larissa 0600",
    "root": "root:root 0600",
}


def flag() -> str:
    value = base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=")
    return "TTP{" + value + "}"


def sync(path: Path, expected: int, flags: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: boardlight$", content):
        raise SystemExit(f"Missing boardlight Lab binding: {path}")
    regex = r'(?m)^answer: "([^"]+)"$'
    matches = list(re.finditer(regex, content))
    if len(matches) != expected:
        raise SystemExit(f"{path} must have {expected} Flag answers")
    for match, value in reversed(list(zip(matches, flags))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("Version must have MAJOR.MINOR.PATCH format")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "boardlight" or manifest.get("version") != args.version:
            raise SystemExit("BoardLight manifest lab/version mismatch")
        if not isinstance(values, dict) or set(values) != set(NAMES):
            raise SystemExit("BoardLight release must contain Web, User and Root Flags")
        if any(not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name]) for name in NAMES):
            raise SystemExit("BoardLight Flag format mismatch")
        if len(set(values.values())) != 3:
            raise SystemExit("BoardLight release Flags must be distinct")
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("BoardLight manifest locations/permissions mismatch")
        action = "reused"
    else:
        values = {name: flag() for name in NAMES}
        while len(set(values.values())) != 3:
            values = {name: flag() for name in NAMES}
        manifest = {
            "lab": "boardlight",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "notes": (
                "The full machine uses one container. Web/User/Root flags are baked at "
                "image build. The user flag is restricted to larissa so the SSH stage "
                "has a distinct objective."
            ),
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(values[name] + "\n", encoding="utf-8")
    sync(WEB_CHALLENGE, 1, [values["web"]])
    sync(USER_CHALLENGE, 2, [values["web"], values["user"]])
    sync(ROOT_CHALLENGE, 3, [values["web"], values["user"], values["root"]])
    print(f"BoardLight {args.version}: {action}; image seeds and Quiz answers synchronized")


if __name__ == "__main__":
    main()
