#!/usr/bin/env python3
"""Compatibility launcher for the isolated HackNet player-path verifier."""
from __future__ import annotations

import builtins
import gzip
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import paramiko

# Paramiko 5 no longer provides Ed25519Key.generate(). The verifier needs only
# an ephemeral key pair, so use its supported RSA generator on this AttackBox.
paramiko.Ed25519Key.generate = staticmethod(lambda: paramiko.RSAKey.generate(2048))

helper_path = Path(__file__).resolve().with_name("player_path.py")
namespace = runpy.run_path(str(helper_path), run_name="hacknet_player_path")


def recover_gpg_passphrase(key_file: Path, workdir: Path, wordlist_arg: str) -> str:
    """Crack gpg2john's native OpenPGP secret-key format with John Jumbo."""
    gpg2john = shutil.which("gpg2john")
    john = shutil.which("john")
    if not gpg2john or not john:
        raise RuntimeError("The GPG stage requires gpg2john and John the Ripper Jumbo")

    wordlist = Path(wordlist_arg).expanduser()
    if not wordlist.is_file() and Path(str(wordlist) + ".gz").is_file():
        wordlist = Path(str(wordlist) + ".gz")
    if not wordlist.is_file():
        raise RuntimeError(f"Wordlist not found: {wordlist}")

    if wordlist.suffix == ".gz":
        expanded = workdir / "rockyou.txt"
        with gzip.open(wordlist, "rb") as source, expanded.open("wb") as target:
            shutil.copyfileobj(source, target)
        wordlist = expanded

    extracted = subprocess.run(
        [gpg2john, str(key_file)],
        text=True,
        capture_output=True,
        timeout=60,
        check=True,
    )
    hashes = [line for line in extracted.stdout.splitlines() if "$gpg$" in line]
    if not hashes:
        raise RuntimeError("gpg2john did not produce a supported OpenPGP secret-key hash")

    hash_file = workdir / "sandy-gpg.john"
    pot_file = workdir / "john.pot"
    hash_file.write_text("\n".join(hashes) + "\n", encoding="utf-8")

    subprocess.run(
        [
            john,
            "--format=gpg",
            f"--wordlist={wordlist}",
            f"--pot={pot_file}",
            str(hash_file),
        ],
        text=True,
        capture_output=True,
        timeout=900,
    )
    shown = subprocess.run(
        [
            john,
            "--format=gpg",
            "--show",
            f"--pot={pot_file}",
            str(hash_file),
        ],
        text=True,
        capture_output=True,
        timeout=60,
    )
    for line in shown.stdout.splitlines():
        if ":" not in line:
            continue
        candidate = line.split(":", 1)[1].split(":", 1)[0]
        if candidate:
            return candidate

    detail = (shown.stderr or shown.stdout)[-2500:]
    raise RuntimeError(f"John Jumbo did not recover the GPG passphrase.\n{detail}")


namespace["main"].__globals__["recover_gpg_passphrase"] = recover_gpg_passphrase

original_print = builtins.print


def acceptance_print(*args, **kwargs):
    updated = []
    for value in args:
        if isinstance(value, str):
            value = value.replace(
                "Hashcat mode 17010",
                "John the Ripper Jumbo (gpg format)",
            )
        updated.append(value)
    original_print(*updated, **kwargs)


builtins.print = acceptance_print
try:
    if len(sys.argv) == 1:
        sys.argv = [
            str(helper_path),
            "--base-url", "http://hacknet-target",
            "--ssh-host", "hacknet-target",
            "--ssh-port", "22",
            "--stop-after", os.environ.get("HACKNET_STOP_AFTER", "root"),
            "--wordlist", "/usr/share/wordlists/rockyou.txt.gz",
            "--workdir", "/tmp/hacknet-player-path",
        ]
    else:
        sys.argv[0] = str(helper_path)
    namespace["main"]()
finally:
    builtins.print = original_print
