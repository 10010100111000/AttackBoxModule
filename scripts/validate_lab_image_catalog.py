#!/usr/bin/env python3
"""Validate that every immediate Lab Dockerfile has one image-catalog record."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog/lab-images.json"
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$")


def main() -> None:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    if catalog.get("schema_version") != 1:
        raise SystemExit("catalog/lab-images.json must use schema_version 1")
    if catalog.get("repository") != "ghcr.io/10010100111000/attackbox-labs":
        raise SystemExit("image catalog repository does not match the configured GHCR package")

    actual = {
        path.parent.name
        for path in (ROOT / "labs").glob("*/Dockerfile")
        if path.is_file() and not path.is_symlink()
    }
    entries = catalog.get("images")
    if not isinstance(entries, list):
        raise SystemExit("image catalog images must be an array")

    by_slug = {}
    for entry in entries:
        slug = entry.get("slug")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise SystemExit(f"invalid image catalog slug: {slug!r}")
        if slug in by_slug:
            raise SystemExit(f"duplicate image catalog entry: {slug}")
        by_slug[slug] = entry

    missing = sorted(actual - set(by_slug))
    stale = sorted(set(by_slug) - actual)
    if missing or stale:
        raise SystemExit(f"image catalog/Dockerfile inventory mismatch; missing={missing}, stale={stale}")

    for slug, entry in by_slug.items():
        expected_path = f"labs/{slug}"
        expected_dockerfile = f"{expected_path}/Dockerfile"
        if entry.get("path") != expected_path or entry.get("dockerfile") != expected_dockerfile:
            raise SystemExit(f"{slug}: catalog path does not match its immediate Lab Dockerfile")

        status = entry.get("status")
        if status not in {"versioned", "unpublished", "legacy", "blocked", "sha-only-unresolved"}:
            raise SystemExit(f"{slug}: invalid image status {status!r}")

        version = entry.get("published_image_version")
        image = entry.get("published_image")
        digest = entry.get("published_image_digest")
        immutable = entry.get("published_image_immutable_tag")

        if status == "versioned":
            if not version or not VERSION_RE.fullmatch(version):
                raise SystemExit(f"{slug}: versioned image has no valid SemVer version")
            expected_tag = f"ghcr.io/10010100111000/attackbox-labs:{slug}-v{version}"
            sha_prefix = f"ghcr.io/10010100111000/attackbox-labs:{slug}-sha-"
            valid_immutable = immutable == expected_tag or (
                isinstance(immutable, str)
                and immutable.startswith(sha_prefix)
                and re.fullmatch(r"[0-9a-f]{12}", immutable[len(sha_prefix):])
                and entry.get("published_commit", "").startswith(immutable[len(sha_prefix):])
            )
            if image != expected_tag or not valid_immutable:
                raise SystemExit(f"{slug}: published image must use its SemVer tag and a matching immutable SemVer/SHA tag")
            if not digest or not DIGEST_RE.fullmatch(digest):
                raise SystemExit(f"{slug}: versioned image has no valid manifest digest")
        elif version:
            raise SystemExit(f"{slug}: non-versioned image unexpectedly declares a SemVer version")

        if status in {"blocked", "sha-only-unresolved"} and not entry.get("image_migration_error"):
            raise SystemExit(f"{slug}: blocked migration requires an explanatory error")
        if status == "unpublished" and image:
            raise SystemExit(f"{slug}: unpublished image must not declare a published image reference")

        history = entry.get("published_image_history", [])
        if not isinstance(history, list):
            raise SystemExit(f"{slug}: published_image_history must be an array")
        for record in history:
            if not record.get("image") or not record.get("digest") or not DIGEST_RE.fullmatch(record["digest"]):
                raise SystemExit(f"{slug}: history entries require an image reference and valid digest")

    print(
        f"Lab image catalog: {len(by_slug)} records match "
        f"{len(actual)} immediate labs/*/Dockerfile entries."
    )
    counts = {status: sum(entry.get("status") == status for entry in entries)
              for status in ("versioned", "unpublished", "legacy", "blocked", "sha-only-unresolved")}
    print("Image states: " + ", ".join(f"{key}={value}" for key, value in counts.items()))


if __name__ == "__main__":
    main()
