#!/usr/bin/env python3
"""Compatibility entrypoint for the authoritative external player-side chain."""
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

base = os.environ.get("METATWO_URL", "http://127.0.0.1:18080")
target = urlsplit(base)
env = os.environ.copy()
env["METATWO_TEST_HOST"] = target.hostname or "127.0.0.1"
env["METATWO_HTTP_PORT"] = str(target.port or 80)
env.setdefault("METATWO_FTP_PORT", "10021")
env.setdefault("METATWO_SSH_PORT", "10022")

script = Path(__file__).resolve().parents[1] / "tests" / "external-smoke.sh"
try:
    subprocess.run(["bash", str(script)], env=env, check=True)
except subprocess.CalledProcessError as exc:
    print(f"MetaTwo player-side E2E failed with exit code {exc.returncode}", file=sys.stderr)
    sys.exit(exc.returncode)
