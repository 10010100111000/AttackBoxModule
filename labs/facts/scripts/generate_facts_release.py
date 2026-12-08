#!/usr/bin/env python3
"""Validate the immutable Facts Flag release and all Challenge Quiz mappings."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/facts"
MANIFEST_DIR = LAB / "flags/releases"
CHALLENGES = {
    "cms": ROOT / "challenges/facts-cms/ReadingRoom.md",
    "web": ROOT / "challenges/facts-web/AccountReview.md",
    "linux": ROOT / "challenges/facts-linux/QuietLedger.md",
}
FLAG_RE = re.compile(r"^TTP[{][a-z2-7]{16}[}]$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$")
QUIZ_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")


def read_quizzes(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    blocks = QUIZ_RE.findall(text)
    if not blocks or len(blocks) > 30:
        raise SystemExit(f"Invalid Quiz count in {path}")
    quizzes = []
    for index, block in enumerate(blocks, 1):
        kind = re.search(r"(?m)^kind:\s*(flag|question)\s*$", block)
        answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
        if not kind or not answer:
            raise SystemExit(f"Quiz {index} must define kind and a quoted answer in {path}")
        quizzes.append((kind.group(1), answer.group(1)))
    return quizzes


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semver, for example 1.1.0")

    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    expected_names = {"cms_admin", "user", "root"}
    if manifest.get("lab") != "facts" or manifest.get("version") != args.version:
        raise SystemExit("Facts release manifest Lab/version mismatch")
    if set(flags) != expected_names:
        raise SystemExit("Facts 1.1.0 requires CMS Admin, User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Invalid Facts Flag format")
    if len(set(flags.values())) != 3:
        raise SystemExit("Facts CMS Admin, User and Root Flags must be different")
    if set(manifest.get("locations", {})) != expected_names:
        raise SystemExit("Facts release locations must describe all three Flags")

    for name in ("cms_admin", "user", "root"):
        target = LAB / f"flags/{name}.txt"
        if target.read_text(encoding="utf-8").strip() != flags[name]:
            raise SystemExit(f"{name} Flag seed does not match the immutable release manifest")

    expected = {
        "cms": {
            "flags": [flags["cms_admin"]],
            "questions": [],
        },
        "web": {
            "flags": [flags["cms_admin"], flags["user"]],
            "questions": ["role", "S3", "internal", "trivia"],
        },
        "linux": {
            "flags": [flags["cms_admin"], flags["user"], flags["root"]],
            "questions": ["other", "/usr/bin/facter", "custom facts"],
        },
    }
    for name, path in CHALLENGES.items():
        text = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: facts$", text):
            raise SystemExit(f"Challenge is not mapped to Facts: {path}")
        quizzes = read_quizzes(path)
        actual_flags = [answer for kind, answer in quizzes if kind == "flag"]
        actual_questions = [answer for kind, answer in quizzes if kind == "question"]
        if actual_flags != expected[name]["flags"]:
            raise SystemExit(f"{name} Challenge Flag order/mapping mismatch: {path}")
        if actual_questions != expected[name]["questions"]:
            raise SystemExit(f"{name} Challenge question mapping mismatch: {path}")

    print("PASS: immutable Facts 1.1.0 three-Flag release, target seeds and all Challenge Quiz answers agree")


if __name__ == "__main__":
    main()
