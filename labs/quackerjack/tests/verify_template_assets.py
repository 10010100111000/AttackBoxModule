#!/usr/bin/env python3
"""Verify Quackerjack template assets against the pinned upstream Git blobs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LOCK = ROOT / "labs/quackerjack/source-lock.json"
ASSET_ROOT = ROOT / "labs/quackerjack/templates"


def git_blob_sha(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def main() -> int:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    assets = lock["template_assets"]
    if assets["upstream_application_repo"] != "rconfig/rconfig-v3":
        raise SystemExit("FAIL: unexpected template asset source repository")
    if assets["application_commit"] != "20f4e3d87e84663d922b937842fddd9af1b68dd9":
        raise SystemExit("FAIL: unexpected pinned upstream application commit")

    for entry in assets["files"]:
        path = ASSET_ROOT / entry["path"]
        if not path.is_file():
            raise SystemExit(f"FAIL: missing template asset {entry['path']}")
        actual = git_blob_sha(path.read_bytes())
        expected = entry["upstream_git_blob"]
        if actual != expected:
            raise SystemExit(
                f"FAIL: {entry['path']} differs from upstream Git blob "
                f"(expected {expected}, got {actual})"
            )
        print(f"PASS: {entry['path']} matches official upstream blob {actual}")

    print("PASS: all Quackerjack default templates match the pinned official source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
