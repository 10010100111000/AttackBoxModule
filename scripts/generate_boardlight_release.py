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
FULL_CHALLENGE = ROOT / "challenges/boardlight/BoardLight.md"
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


def quiz_blocks(content: str, path: Path) -> list[tuple[re.Match, str, str, str]]:
    pattern = re.compile(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$")
    parsed = []
    for match in pattern.finditer(content):
        block = match.group(1)
        kind = re.search(r"(?m)^kind:\\s*(flag|question)\\s*$", block)
        title = re.search(r"(?m)^title:\\s*(.+?)\\s*$", block)
        answer = re.search(r'(?m)^answer:\\s*"([^"]+)"\\s*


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
    sync(FULL_CHALLENGE, 3, [values[name] for name in NAMES])
    validate_web_vhost_quiz(WEB_CHALLENGE)
    print(f"BoardLight {args.version}: {action}; image seeds and Quiz answers synchronized")


if __name__ == "__main__":
    main()
, block)
        if not kind or not title or not answer:
            raise SystemExit(f"{path} contains a malformed Quiz block")
        parsed.append((match, kind.group(1), title.group(1), answer.group(1)))
    return parsed


def sync(path: Path, expected: int, flags: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: boardlight$", content):
        raise SystemExit(f"Missing boardlight Lab binding: {path}")
    quizzes = quiz_blocks(content, path)
    flag_answers = []
    for block_match, kind, title, answer in quizzes:
        if kind == "flag":
            block = block_match.group(1)
            answer_match = re.search(r'(?m)^answer:\\s*"([^"]+)"\\s*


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
    sync(FULL_CHALLENGE, 3, [values[name] for name in NAMES])
    print(f"BoardLight {args.version}: {action}; image seeds and Quiz answers synchronized")


if __name__ == "__main__":
    main()
, block)
            flag_answers.append((block_match.start(1) + answer_match.start(1),
                                 block_match.start(1) + answer_match.end(1)))
    if len(flag_answers) != expected:
        raise SystemExit(f"{path} must have {expected} Flag answers; found {len(flag_answers)}")
    for (start, end), value in reversed(list(zip(flag_answers, flags))):
        content = content[:start] + value + content[end:]
    path.write_text(content, encoding="utf-8")


def validate_web_vhost_quiz(path: Path) -> None:
    content = path.read_text(encoding="utf-8")
    questions = [
        (title, answer)
        for _, kind, title, answer in quiz_blocks(content, path)
        if kind == "question"
    ]
    expected = ("识别隐藏 CRM 虚拟主机", "crm.boardlight.trytopwn.test")
    if expected not in questions:
        raise SystemExit(f"{path} must retain the evidence-based hidden CRM VHost Quiz")
    block = next(
        match.group(1)
        for match in re.finditer(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$", content)
        if re.search(r"(?m)^title:\\s*识别隐藏 CRM 虚拟主机\\s*$", match.group(1))
    )
    if not re.search(r"(?m)^hint:\\s*\\|\\s*$", block):
        raise SystemExit(f"{path} hidden CRM VHost Quiz must include a Hint")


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
    sync(FULL_CHALLENGE, 3, [values[name] for name in NAMES])
    print(f"BoardLight {args.version}: {action}; image seeds and Quiz answers synchronized")


if __name__ == "__main__":
    main()
