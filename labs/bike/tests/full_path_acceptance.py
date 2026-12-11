#!/usr/bin/env python3
"""Run the complete Bike player path: full TCP discovery, then HTTP exploitation."""
from __future__ import annotations

import os
import subprocess
import sys
import xml.etree.ElementTree as ET

TARGET = os.environ.get("TARGET_HOST", "bike-full-target")
URL = f"http://{TARGET}:80"
EXPECTED_FLAG = os.environ.get("EXPECTED_FLAG", "")


def main() -> None:
    if not EXPECTED_FLAG:
        raise SystemExit("EXPECTED_FLAG is required")

    scan = subprocess.run(
        ["nmap", "-Pn", "-sT", "-sC", "-sV", "-T4", "--open", "-p-", "-oX", "-", TARGET],
        check=False,
        capture_output=True,
        text=True,
        timeout=240,
    )
    if scan.returncode != 0:
        raise SystemExit(f"Nmap failed: {scan.stderr[-1000:]}")

    root = ET.fromstring(scan.stdout)
    open_ports: dict[int, str] = {}
    for port in root.findall(".//port"):
        state = port.find("state")
        if state is not None and state.get("state") == "open":
            service = port.find("service")
            open_ports[int(port.get("portid", "0"))] = (
                service.get("name", "unknown") if service is not None else "unknown"
            )

    if sorted(open_ports) != [22, 80]:
        raise SystemExit(f"Unexpected open TCP ports/services: {open_ports}")
    if open_ports[22] != "ssh" or open_ports[80] != "http":
        raise SystemExit(f"Unexpected service identification: {open_ports}")
    print("PASS: full TCP scan found 22/tcp (ssh) and 80/tcp (http); two open ports.")

    exploit = subprocess.run(
        [sys.executable, "/exploit.py", "--url", URL],
        check=False,
        capture_output=True,
        text=True,
        timeout=90,
    )
    output = exploit.stdout + exploit.stderr
    if exploit.returncode != 0:
        raise SystemExit(f"HTTP exploit failed: {output[-1500:]}")
    if EXPECTED_FLAG not in output:
        raise SystemExit("HTTP exploit did not retrieve the exact instance Flag")
    if "root" not in output:
        raise SystemExit("HTTP exploit did not verify the root execution identity")
    print("PASS: full challenge continued from service discovery through HTTP SSTI to the exact Flag.")


if __name__ == "__main__":
    main()
