#!/usr/bin/env python3
"""Generate a versioned Shocker User/Root Flag pair and synchronize all Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/shocker/flags"
MANIFEST_DIR = FLAG_DIR / "releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "integrated": (ROOT / "challenges/shocker/Shocker.md", ["user", "root"]),
    "shellshock": (ROOT / "challenges/shocker-cgi-shellshock/Uptime Monitor.md", ["user"]),
    "sudo": (ROOT / "challenges/shocker-sudo-perl/Maintenance Audit.md", ["user", "root"]),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"user", "root"}:
        raise SystemExit("Shocker manifest must contain User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Shocker manifest contains an invalid Flag")
    if len(set(flags.values())) != 2:
        raise SystemExit("Shocker User and Root Flags must be distinct")


FENCE_RE = re.compile(r"^(~{3,}|\x60{3,})(.*)$")
HEADER_RE = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|\Z)")


def lab_binding(content: str) -> str | None:
    header = HEADER_RE.match(content)
    if not header:
        return None
    values = re.findall(r"(?m)^[ \t]*lab:[ \t]*([^\r\n]+)$", header[1])
    if len(values) != 1:
        return None
    return values[0].split(" #", 1)[0].strip().strip("'\"").removeprefix("./labs/").lower()


def flag_answer_spans(content: str, count: int) -> list[tuple[int, int]]:
    """Select only quoted answers of explicit, top-level Flag Quiz blocks."""
    header = HEADER_RE.match(content)
    if not header or lab_binding(content) != "shocker":
        raise ValueError("Challenge must have lab: shocker")
    spans = []
    fence = None
    info = ""
    body_start = 0
    offset = header.end()
    for line in content[offset:].splitlines(keepends=True):
        bare = line.rstrip("\r\n")
        if fence is None:
            opening = FENCE_RE.fullmatch(bare)
            if opening:
                fence, info = opening[1], opening[2].strip()
                body_start = offset + len(line)
        elif re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + ",}[ \t]*", bare):
            if info == "quiz":
                body = content[body_start:offset]
                kinds = re.findall(r"(?m)^kind:[ \t]*(\S+)[ \t]*$", body)
                if len(kinds) != 1 or kinds[0] not in {"question", "flag"}:
                    raise ValueError("each Quiz needs one recognized kind")
                answers = list(re.finditer(r'(?m)^answer:[ \t]*"([^"\r\n]+)"[ \t]*$', body))
                if len(answers) != 1 or len(re.findall(r"(?m)^answer:", body)) != 1:
                    raise ValueError("each Quiz needs exactly one quoted answer")
                if kinds[0] == "flag":
                    start, end = answers[0].span(1)
                    spans.append((body_start + start, body_start + end))
            fence = None
        offset += len(line)
    if fence is not None:
        raise ValueError("unclosed Markdown fence")
    if len(spans) != count:
        raise ValueError(f"expected {count} Flag Quizzes, found {len(spans)}")
    return spans


def replace_flag_answers(content: str, values: list[str]) -> str:
    spans = flag_answer_spans(content, len(values))
    for (start, end), value in reversed(list(zip(spans, values))):
        content = content[:start] + value + content[end:]
    return content


def sync_answers(path: Path, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    path.write_text(replace_flag_answers(content, values), encoding="utf-8")


def check_release(version: str) -> None:
    manifest = json.loads((MANIFEST_DIR / f"{version}.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("version") != version:
        raise ValueError("Shocker release manifest version mismatch")
    flags = manifest.get("flags")
    if not isinstance(flags, dict):
        raise ValueError("Shocker manifest is missing flags")
    validate_flags(flags)
    for name, value in flags.items():
        if (FLAG_DIR / f"{name}.txt").read_text(encoding="utf-8").strip() != value:
            raise ValueError(f"{name} seed does not match Manifest")
    expected = {path for path, _ in CHALLENGES.values()}
    bound = set()
    for path in (ROOT / "challenges").rglob("*.md"):
        if path.name.lower() in {"readme.md", "writeup.md"}:
            continue
        if lab_binding(path.read_text(encoding="utf-8")) == "shocker":
            bound.add(path)
    if bound != expected:
        raise ValueError("Shocker Challenge bindings do not match release mapping")
    for path, names in CHALLENGES.values():
        content = path.read_text(encoding="utf-8")
        if replace_flag_answers(content, [flags[name] for name in names]) != content:
            raise ValueError(f"{path.name}: Flag Quiz differs from Manifest")
        header = HEADER_RE.match(content)
        for field in ("category", "tags", "summary", "level", "lab"):
            if not header or not re.search(rf"(?m)^{field}:", header[1]):
                raise ValueError(f"{path.name}: missing {field}")
        if not path.with_name("writeup.md").is_file():
            raise ValueError(f"{path.name}: missing Challenge Writeup")
    print(f"PASS: Shocker {version} Manifest, seeds, three Challenge bindings and Flag Quizzes agree")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="verify committed files without writing")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    if args.check:
        try:
            check_release(version)
        except (OSError, ValueError) as error:
            raise SystemExit(f"Shocker consistency check failed: {error}") from error
        return

    # Validate all Challenge structures before changing release artifacts.
    for path, names in CHALLENGES.values():
        flag_answer_spans(path.read_text(encoding="utf-8"), len(names))
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Shocker release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Shocker release manifest is missing its flags object")
        validate_flags(flags)
        action = "reused"
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        while flags["user"] == flags["root"]:
            flags["root"] = new_flag()
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        validate_flags(flags)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for name, value in flags.items():
        (FLAG_DIR / f"{name}.txt").write_text(value + "\n", encoding="utf-8")

    for challenge_name, (path, names) in CHALLENGES.items():
        sync_answers(path, [flags[name] for name in names])

    print(f"Shocker release {version}: {action}; image seeds and three Challenge answer files synchronized")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
