#!/usr/bin/env python3
import os
import subprocess
import time
import urllib.request

CONTAINER = os.environ.get("TIMING_CONTAINER", "timing-e2e")
BASE_URL = os.environ.get("TIMING_BASE_URL", "http://127.0.0.1:18080")


def wait_healthy():
    for _ in range(45):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/login.php", timeout=3) as resp:
                if resp.status == 200:
                    return
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("Container did not become healthy after restart")


subprocess.run(["docker", "restart", CONTAINER], check=True)
wait_healthy()
print("restart_check passed")
