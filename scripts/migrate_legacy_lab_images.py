#!/usr/bin/env python3
"""Pin catalogued legacy Lab image aliases to immutable v1.0.0 tags.

This migration does not build images, change Flags, or run E2E. It copies the
existing registry manifest to a version tag and verifies that the digest is
identical before changing the Catalog. Conflicts are recorded per Lab so one
stale image does not prevent unrelated images from being migrated.
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

CATALOG = Path("catalog/lab-images.json")
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "").lower()
REPOSITORY = f"ghcr.io/{OWNER}/attackbox-labs"
RUN_URL = (
    f'{os.environ.get("GITHUB_SERVER_URL", "https://github.com")}/'
    f'{os.environ.get("GITHUB_REPOSITORY", "10010100111000/AttackBoxModule")}/'
    f'actions/runs/{os.environ.get("GITHUB_RUN_ID", "unknown")}'
)


def registry_token() -> str:
    user = os.environ["REGISTRY_USER"]
    password = os.environ["REGISTRY_TOKEN"]
    credentials = base64.b64encode(f"{user}:{password}".encode()).decode()
    query = urlencode({"service": "ghcr.io", "scope": f"repository:{OWNER}/attackbox-labs:pull"})
    request = Request(
        "https://ghcr.io/token?" + query,
        headers={"Authorization": "Basic " + credentials},
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    token = payload.get("token") or payload.get("access_token")
    if not token:
        raise SystemExit("GHCR did not issue a read token; refusing legacy migration")
    return token


def list_registry_tags(token: str) -> list[str]:
    tags: list[str] = []
    url = f"https://ghcr.io/v2/{OWNER}/attackbox-labs/tags/list?n=1000"
    seen: set[str] = set()
    while url:
        if url in seen:
            raise SystemExit("GHCR returned a repeated pagination URL; refusing incomplete migration")
        seen.add(url)
        if len(seen) > 10:
            raise SystemExit("GHCR tag listing exceeded 10 pages; refusing incomplete migration")
        request = Request(url, headers={"Authorization": "Bearer " + token})
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
            tags.extend(payload.get("tags") or [])
            link = response.headers.get("Link", "")
        match = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = urljoin(url, match.group(1)) if match else None
    return tags


def registry_digest(token: str, tag: str) -> str | None:
    request = Request(
        f"https://ghcr.io/v2/{OWNER}/attackbox-labs/manifests/{tag}",
        method="HEAD",
        headers={
            "Authorization": "Bearer " + token,
            "Accept": ", ".join([
                "application/vnd.oci.image.index.v1+json",
                "application/vnd.oci.image.manifest.v1+json",
                "application/vnd.docker.distribution.manifest.list.v2+json",
                "application/vnd.docker.distribution.manifest.v2+json",
            ]),
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            return response.headers.get("Docker-Content-Digest")
    except HTTPError as error:
        if error.code == 404:
            return None
        raise


def inspect_digest(image: str) -> str | None:
    try:
        result = subprocess.run(
            ["docker", "buildx", "imagetools", "inspect", image],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=90,
        )
    except subprocess.TimeoutExpired:
        print(f"Timed out inspecting registry manifest: {image}", flush=True)
        return None
    if result.returncode:
        return None
    for line in result.stdout.splitlines():
        if line.startswith("Digest:"):
            return line.split(":", 1)[1].strip()
    return None


def block(machine: dict, reason: str) -> None:
    machine["image_migration_status"] = "blocked"
    machine["status"] = "blocked"
    machine["image_migration_error"] = reason
    machine["image_migration_evidence"] = RUN_URL
    print(f'{machine["id"]}: BLOCKED: {reason}')


def main() -> None:
    if not OWNER:
        raise SystemExit("GITHUB_REPOSITORY_OWNER is required")
    token = registry_token()
    all_tags = list_registry_tags(token)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    migrated: list[str] = []
    blocked: list[str] = []
    untracked: list[str] = []

    for machine in catalog["images"]:
        slug = machine["slug"]
        if machine.get("published_image_version"):
            continue

        current_image = machine.get("published_image")
        prefix = REPOSITORY + ":"
        if not current_image:
            discovered_latest = f"{slug}-latest"
            if discovered_latest in all_tags:
                current_image = prefix + discovered_latest
                machine["published_image"] = current_image
                print(f"{slug}: discovered an existing GHCR latest tag missing from Catalog")
            else:
                sha_tags = [tag for tag in all_tags if tag.startswith(slug + "-sha-")]
                if sha_tags:
                    untracked.append(slug)
                    machine["status"] = "sha-only-unresolved"
                    machine["image_migration_status"] = "blocked"
                    machine["image_migration_error"] = "SHA-only GHCR tags exist but no authoritative current image pointer is recorded"
                    machine["image_migration_evidence"] = RUN_URL
                    print(f"{slug}: SHA-only tags exist but there is no authoritative current image pointer; not guessing")
                continue

        refs = []
        for value in (machine.get("published_image_immutable_tag"), current_image):
            if value and value not in refs:
                if not value.startswith(prefix):
                    block(machine, f"unexpected legacy image reference: {value}")
                    blocked.append(slug)
                    break
                refs.append(value)
        if slug in blocked:
            continue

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

        if not source and expected_digest:
            candidates = [
                tag for tag in all_tags
                if tag.startswith(slug + "-") and tag not in {ref[len(prefix):] for ref in refs}
            ]
            candidates.sort(key=lambda tag: (not "-sha-" in tag, tag))
            for tag in candidates:
                if registry_digest(token, tag) == expected_digest:
                    source = prefix + tag
                    source_digest = expected_digest
                    print(f"{slug}: recovered matching legacy source tag by Catalog digest: {tag}")
                    break

        if not source or not source_digest:
            block(machine, "no legacy tag matches the Catalog digest; no tag was changed")
            blocked.append(slug)
            continue

        version_pattern = re.compile(
            rf"^{re.escape(slug)}-v(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$"
        )
        version_entries = []
        matching_versions = []
        for tag in all_tags:
            match = version_pattern.fullmatch(tag)
            if not match:
                continue
            version_tuple = tuple(map(int, match.groups()))
            version_entries.append((version_tuple, tag))
            if registry_digest(token, tag) == source_digest:
                matching_versions.append((version_tuple, tag))

        if matching_versions:
            version_tuple, target_tag = max(matching_versions)
            print(f"{slug}: reusing existing SemVer tag {target_tag} for the current image")
        else:
            if version_entries:
                major, minor, patch = max(item[0] for item in version_entries)
                version_tuple = (major, minor, patch + 1)
            else:
                version_tuple = (1, 0, 0)
            target_tag = f"{slug}-v{version_tuple[0]}.{version_tuple[1]}.{version_tuple[2]}"

        target = f"{REPOSITORY}:{target_tag}"
        target_digest = inspect_digest(target)
        if target_digest and target_digest != source_digest:
            block(machine, f"{target} already exists with a different digest; left unchanged")
            blocked.append(slug)
            continue
        if not target_digest:
            try:
                subprocess.run(
                    [
                        "docker", "buildx", "imagetools", "create",
                        "--prefer-index=false", "--tag", target, source,
                    ],
                    check=True,
                    timeout=90,
                )
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                block(machine, f"registry manifest copy failed or timed out for {target}; source was left unchanged")
                blocked.append(slug)
                continue
            target_digest = inspect_digest(target)
            if target_digest != source_digest:
                block(machine, f"manifest digest changed while creating {target}; target was not recorded")
                blocked.append(slug)
                continue

        history = machine.setdefault("published_image_history", [])
        for existing_tuple, existing_tag in version_entries:
            existing_digest = registry_digest(token, existing_tag)
            if not existing_digest:
                continue
            existing_version = ".".join(map(str, existing_tuple))
            existing_record = {
                "image": f"{REPOSITORY}:{existing_tag}",
                "immutable_tag": f"{REPOSITORY}:{existing_tag}",
                "commit": None,
                "digest": existing_digest,
                "version": existing_version,
                "evidence": machine.get("image_publish_evidence"),
            }
            existing_identity = (existing_record["image"], existing_record["digest"], existing_record["commit"])
            if not any(
                (item.get("image"), item.get("digest"), item.get("commit")) == existing_identity
                for item in history
            ):
                history.append(existing_record)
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
        machine["published_image_version"] = ".".join(map(str, version_tuple))
        machine["status"] = "versioned"
        machine["image_migration_status"] = "complete"
        machine.pop("image_migration_error", None)
        machine["image_migration_evidence"] = RUN_URL
        migrated.append(slug)
        print(f"{slug}: pinned legacy image to {target_tag} ({source_digest})", flush=True)

    if migrated or blocked:
        CATALOG.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + chr(10),
            encoding="utf-8",
        )
    print(
        f"Legacy image migration: {len(migrated)} migrated, "
        f"{len(blocked)} blocked, {len(untracked)} SHA-only/untracked. "
        "No image builds or E2E."
    )


if __name__ == "__main__":
    main()
