#!/usr/bin/env python3
"""Assert that the pinned rConfig image retains the original CVE-2020-10879 code path."""
from __future__ import annotations

import subprocess

result = subprocess.run(
    [
        "docker",
        "exec",
        "quackerjack-smoke",
        "cat",
        "/home/rconfig/www/lib/crud/search.crud.php",
    ],
    check=True,
    capture_output=True,
    text=True,
)
source = result.stdout

checks = {
    "authenticated session guard": "if (!$session->logged_in)" in source,
    "nodeId is wrapped into a path component": "$nodeId = '/' . $nodeId . '/';" in source,
    "nodeId reaches the original find command": 'exec("find /home/rconfig/data" . $subDir . $nodeId' in source,
    "the configuration-search command uses the same nodeId path": "$command = 'find /home/rconfig/data' . $subDir . $nodeId" in source,
}

for label, passed in checks.items():
    if not passed:
        raise SystemExit(f"FAIL: original CVE-2020-10879 source behavior missing: {label}")
    print(f"PASS: {label}")

print("PASS: pinned rConfig image retains the original authenticated CVE-2020-10879 source path")
