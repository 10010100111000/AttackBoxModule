#!/usr/bin/env python3
"""Exercise Ignition's normal runnable-solution file-write behavior on a disposable fixture."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1].rstrip("/")
PATH = "/_ignition/execute-solution"
BODY = {
    "solution": "Facade\\Ignition\\Solutions\\MakeViewVariableOptionalSolution",
    "parameters": {
        "viewFile": "/home/developer/myproject/storage/framework/views/horizontall-ignition-solution-smoke.blade.php",
        "variableName": "horizontall_marker",
    },
}


request = urllib.request.Request(
    BASE + PATH,
    data=json.dumps(BODY).encode(),
    headers={
        "Accept": "application/json",
        "Content-Type": "application/json",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(request, timeout=20) as response:
        status = response.status
        response_body = response.read().decode(errors="replace")
except urllib.error.HTTPError as error:
    status = error.code
    response_body = error.read().decode(errors="replace")

if status != 200:
    raise SystemExit(
        f"Ignition's original runnable solution did not complete: "
        f"HTTP {status}: {response_body[:500]}"
    )

print(
    "Ignition 2.5.1 MakeViewVariableOptionalSolution completed against "
    "a disposable Blade fixture under Laravel's storage/framework/views directory."
)
