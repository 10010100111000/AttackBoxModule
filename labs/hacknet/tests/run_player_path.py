#!/usr/bin/env python3
"""Compatibility launcher for the isolated HackNet player-path verifier."""
from __future__ import annotations

import runpy
import sys

import paramiko

# Paramiko 5 no longer provides Ed25519Key.generate(). The verifier needs only
# an ephemeral key pair, so use its supported RSA generator on this AttackBox.
paramiko.Ed25519Key.generate = staticmethod(lambda: paramiko.RSAKey.generate(2048))

sys.argv = [
    "/opt/player_path.py",
    "--base-url", "http://hacknet-target",
    "--ssh-host", "hacknet-target",
    "--ssh-port", "22",
    "--http-host", "hacknet.trytopwn.test",
    "--wordlist", "/usr/share/wordlists/rockyou.txt.gz",
    "--workdir", "/tmp/hacknet-player-path",
]
runpy.run_path("/opt/player_path.py", run_name="__main__")
