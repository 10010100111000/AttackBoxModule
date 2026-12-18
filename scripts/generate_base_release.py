#!/usr/bin/env python3
"""Generate versioned Web/User/Root Flags and sync typed Challenge Flag Quizzes."""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB_FLAG = ROOT / "labs/base/web_flag.txt"
USER_FLAG = ROOT / "labs/base/user_flag.txt"
ROOT_FLAG = ROOT / "labs/base/root_flag.txt"
MANIFEST_DIR = ROOT / "labs/base/flags/releases"
BASE_CHALLENGE = ROOT / "challenges/base/Base.md"
WEB_CHALLENGE = ROOT / "challenges/base-web/Base Web.md"
FENCE = chr(126) * 3
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def sync_flag_quiz(content: str, expected_title: str, flag: str) -> str:
    parts = content.split(f"{FENCE}quiz")
    if len(parts) < 2:
        raise SystemExit(f"{expected_title}: no Quiz blocks found")
    updated_parts, matches = [parts[0]], 0
    for part in parts[1:]:
        block, separator, remainder = part.partition(FENCE)
        if not separator:
            raise SystemExit(f"{expected_title}: unclosed Quiz block")
        kind = re.search(r"(?m)^kind:\s*([a-z]+)\s*$", block)
        title = re.search(r"(?m)^title:\s*(.*?)\s*$", block)
        if kind and kind.group(1) == "flag" and title and title.group(1) == expected_title:
            block, count = re.subn(r'(?m)^answer:\s*"[^"]*"\s*$', f'answer: "{flag}"', block)
            if count != 1:
                raise SystemExit(f"{expected_title}: expected one quoted answer, found {count}")
            matches += 1
        updated_parts.append(block + separator + remainder)
    if matches != 1:
        raise SystemExit(f"{expected_title}: expected exactly one matching Flag Quiz, found {matches}")
    return f"{FENCE}quiz".join(updated_parts)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.2.0")
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        web_flag, user_flag, root_flag = (manifest.get(k) for k in ("web_flag", "user_flag", "root_flag"))
        values = (web_flag, user_flag, root_flag)
        if manifest.get("version") != version or not all(
            isinstance(v, str) and FLAG_RE.fullmatch(v) for v in values
        ) or len(set(values)) != 3:
            raise SystemExit("existing Base release manifest is invalid for the three-Flag schema")
        action = "reused"
    else:
        values = []
        while len(values) < 3:
            candidate = new_flag()
            if candidate not in values:
                values.append(candidate)
        web_flag, user_flag, root_flag = values
        manifest = {
            "version": version, "format": "TTP{16-lowercase-base32}",
            "web_flag": web_flag, "user_flag": user_flag, "root_flag": root_flag,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    base_content = BASE_CHALLENGE.read_text(encoding="utf-8")
    base_content = sync_flag_quiz(base_content, "获取 Web Flag", web_flag)
    base_content = sync_flag_quiz(base_content, "获取 User Flag", user_flag)
    base_content = sync_flag_quiz(base_content, "获取 Root Flag", root_flag)
    web_content = WEB_CHALLENGE.read_text(encoding="utf-8")
    web_content = sync_flag_quiz(web_content, "Web 服务账户 Flag", web_flag)
    WEB_FLAG.write_text(web_flag + "\n", encoding="utf-8")
    USER_FLAG.write_text(user_flag + "\n", encoding="utf-8")
    ROOT_FLAG.write_text(root_flag + "\n", encoding="utf-8")
    BASE_CHALLENGE.write_text(base_content, encoding="utf-8")
    WEB_CHALLENGE.write_text(web_content, encoding="utf-8")
    print(f"Base release {version}: {action}; Web/User/Root Flags synchronized to their Challenge stages")
    print("Flag values are intentionally not printed.")

if __name__ == "__main__":
    main()
