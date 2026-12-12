#!/usr/bin/env python3
"""Discover the Joomla vhost from the public Devvortex website over HTTP Host."""
from __future__ import annotations

import argparse
import ipaddress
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
    parser.add_argument("--url", required=True, help="Target IP URL, e.g. http://172.20.0.2")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    target_ip = urllib.parse.urlsplit(base).hostname
    if not target_ip:
        raise SystemExit("Target URL must include an IP address")
    try:
        ipaddress.ip_address(target_ip)
    except ValueError as error:
        raise SystemExit("The initial locator must be the target IP, not a hostname") from error

    status, contact = fetch(base, "/contact.html", target_ip)
    if status != 200:
        raise SystemExit(f"Public contact page returned HTTP {status}")

    email = re.search(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+)", contact)
    if not email:
        raise SystemExit("No public company email address found")
    domain = email.group(1).lower()
    if not domain or "." not in domain:
        raise SystemExit(f"Contact email contains an invalid base domain: {domain!r}")
    print(f"[PASS] Target IP {target_ip} returned the public Contact page", file=sys.stderr)
    print(f"[PASS] Contact email revealed the base domain: {domain}", file=sys.stderr)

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
