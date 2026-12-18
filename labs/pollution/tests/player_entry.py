#!/usr/bin/env python3
"""Discover Pollution's virtual hosts from the public IP entry, then run the player chain."""
from __future__ import annotations

import re
import socket

import requests
import full_chain


def discover() -> tuple[str, str, str]:
    target_ip = socket.gethostbyname("pollution-target")
    base = f"http://{target_ip}"

    landing = requests.get(base + "/", timeout=15)
    assert landing.status_code == 200 and "Make every integration" in landing.text, (
        f"Literal IP:80 did not reach the Collect default vhost: HTTP {landing.status_code}"
    )
    print(f"[PASS] Player starts at literal target IP:80 ({target_ip})", flush=True)

    contact = requests.get(base + "/?page=contact", timeout=15)
    email = re.search(r'href="mailto:([^"]+)"', contact.text)
    assert contact.status_code == 200 and email, "Public Contact page did not expose the Collect domain"
    domain = email.group(1).rsplit("@", 1)[-1].lower()
    assert domain.startswith("collect."), f"Unexpected public email domain: {domain}"
    print(f"[PASS] Public Contact page reveals the base domain {domain}", flush=True)

    candidates = ["forum", "developers", "api", "admin", "dev", "mail", "portal", "staging", "internal"]
    forum_host = None
    developers_host = None
    for label in candidates:
        host = f"{label}.{domain}"
        response = requests.get(base + "/", headers={"Host": host}, timeout=12, allow_redirects=False)
        if response.status_code == 200 and "Collect Employee Forum" in response.text:
            forum_host = host
            print(f"[PASS] Host enumeration identifies the employee forum: {host}", flush=True)
        if response.status_code == 401 and "basic" in response.headers.get("WWW-Authenticate", "").lower():
            developers_host = host
            print(f"[PASS] Host enumeration identifies the protected developer portal: {host}", flush=True)

    assert forum_host is not None, "Forum vhost was not discovered from the public IP entry"
    assert developers_host is not None, "Developer vhost was not discovered from the public IP entry"
    return base, forum_host, developers_host


if __name__ == "__main__":
    base, forum_host, developers_host = discover()
    # Inject the discovered endpoints into the existing network-only player.
    full_chain.BASE = base
    full_chain.FORUM = f"http://{forum_host}"
    full_chain.DEVELOPERS = f"http://{developers_host}"
    full_chain.main()
