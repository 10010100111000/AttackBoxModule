#!/usr/bin/env python3
"""Discover the Joomla vhost from the public Devvortex website over HTTP Host."""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


def fetch(base: str, path: str, host: str) -> tuple[int, str]:
    url = urllib.parse.urljoin(base.rstrip("/") + "/", path.lstrip("/"))
    request = urllib.request.Request(url, headers={"Host": host, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8", "replace")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True, help="Public website URL, e.g. http://devvortex.test")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    public_host = urllib.parse.urlsplit(base).hostname
    if not public_host:
        raise SystemExit("Public URL must include a hostname")

    status, contact = fetch(base, "/contact.html", public_host)
    if status != 200:
        raise SystemExit(f"Public contact page returned HTTP {status}")

    email = re.search(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+)", contact)
    if not email:
        raise SystemExit("No public company email address found")
    domain = email.group(1).lower()
    if domain != public_host.lower():
        raise SystemExit(f"Contact email domain {domain} does not match public host {public_host}")
    print("[PASS] Public contact information identifies the base domain", file=sys.stderr)

    candidates = ("www", "admin", "api", "dev", "mail", "staging")
    for label in candidates:
        candidate = f"{label}.{domain}"
        status, manifest = fetch(base, "/administrator/manifests/files/joomla.xml", candidate)
        if status == 200 and re.search(r"<version>4\.2\.6</version>", manifest):
            print(f"[PASS] HTTP Host enumeration discovered the Joomla vhost: {candidate}", file=sys.stderr)
            print(candidate)
            return

    raise SystemExit("No Joomla 4.2.6 vhost discovered in the candidate set")


if __name__ == "__main__":
    main()
