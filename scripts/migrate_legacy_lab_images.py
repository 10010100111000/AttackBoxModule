#!/usr/bin/env python3
"""Pin catalogued legacy Lab image aliases to immutable v1.0.0 tags.

This migration does not build images, change Flags, or run E2E. It copies the
existing registry manifest to a version tag and verifies that the digest is
identical before changing the Catalog.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

CATALOG = Path("catalog/web-curriculum.json")
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "").lower()
REPOSITORY = f"ghcr.io/{OWNER}/attackbox-labs"
RUN_URL = (
    f'{os.environ.get("GITHUB_SERVER_URL", "https://github.com")}/'
    f'{os.environ.get("GITHUB_REPOSITORY", "10010100111000/AttackBoxModule")}/'
    f'actions/runs/{os.environ.get("GITHUB_RUN_ID", "unknown")}'
)


def inspect_digest(image: str) -> str | None:
    result = subprocess.run(
        ["docker", "buildx", "imagetools", "inspect", image],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        return None
    for line in result.stdout.splitlines():
        if line.startswith("Digest:"):
            return line.split(":", 1)[1].strip()
    return None


def main() -> None:
    if not OWNER:
        raise SystemExit("GITHUB_REPOSITORY_OWNER is required")
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    migrated = []
    for machine in catalog["machines"]:
        slug = machine["id"]
        current_version = machine.get("published_image_version")
        if current_version:
            continue
        current_image = machine.get("published_image")
        if not current_image:
            continue
        prefix = REPOSITORY + ":"
        refs = []
        for value in (machine.get("published_image_immutable_tag"), current_image):
            if value and value not in refs:
                if not value.startswith(prefix):
                    raise SystemExit(f"{slug}: unexpected legacy image reference: {value}")
                refs.append(value)

        expected_digest = machine.get("published_image_digest") or machine.get("image_digest")
        source = None
        source_digest = None
        for candidate in refs:
            candidate_digest = inspect_digest(candidate)
            if not candidate_digest:
                print(f"{slug}: legacy tag unavailable, trying next reference: {candidate}")
                continue
            if expected_digest and candidate_digest != expected_digest:
                print(f"{slug}: digest mismatch for {candidate}; trying next reference")
                continue
            source, source_digest = candidate, candidate_digest
            break
        if not source or not source_digest:
            raise SystemExit(f"{slug}: no legacy tag matches the Catalog digest; refusing migration")

        target = f"{REPOSITORY}:{slug}-v1.0.0"
        target_digest = inspect_digest(target)
        if target_digest and target_digest != source_digest:
            raise SystemExit(f"{slug}: {target} already exists with a different digest")
        if not target_digest:
            subprocess.run(
                [
                    "docker", "buildx", "imagetools", "create",
                    "--prefer-index=false", "--tag", target, source,
                ],
                check=True,
            )
            target_digest = inspect_digest(target)
            if target_digest != source_digest:
                raise SystemExit(f"{slug}: manifest digest changed while creating {target}")

        history = machine.setdefault("published_image_history", [])
        previous = {
            "image": current_image,
            "immutable_tag": machine.get("published_image_immutable_tag"),
            "commit": machine.get("published_commit"),
            "digest": source_digest,
            "version": "legacy-unversioned",
            "evidence": machine.get("image_publish_evidence"),
        }
        identity = (previous["image"], previous["digest"], previous["commit"])
        if not any(
            (item.get("image"), item.get("digest"), item.get("commit")) == identity
            for item in history
        ):
            history.append(previous)

        machine["published_image"] = target
        machine["published_image_immutable_tag"] = target
        machine["published_image_digest"] = source_digest
        machine["published_image_version"] = "1.0.0"
        machine["image_migration_evidence"] = RUN_URL
        migrated.append((slug, target, source_digest))
        print(f"{slug}: pinned legacy image to v1.0.0 ({source_digest})")

    if migrated:
        CATALOG.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + chr(10),
            encoding="utf-8",
        )
    print(f"Legacy image migration complete: {len(migrated)} migrated, no image builds or E2E.")
    

if __name__ == "__main__":
    main()
