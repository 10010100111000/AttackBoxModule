#!/usr/bin/env python3
"""Run one focused Shared Challenge from a fresh public entry point."""
import os
import sys

import attack

STAGE = os.environ.get("SHARED_STAGE", "root")
if STAGE not in {"web", "user", "root"}:
    raise SystemExit("SHARED_STAGE must be web, user or root")

class StopAtStage(Exception):
    pass

if STAGE == "web":
    original = attack.raw_cookie_request
    def stop_after_web_flag(cookie_key):
        response = original(cookie_key)
        if attack.WEB_PROBE in response:
            print("PASS: exact Web Flag retrieved through the public checkout route", flush=True)
            raise StopAtStage()
        print("DEBUG: checkout response did not contain the expected Web Flag", flush=True)
        print(response[-6000:], flush=True)
        return response
    attack.raw_cookie_request = stop_after_web_flag

if STAGE == "user":
    original = attack.dan_ssh
    def stop_after_user_flag(key_path, remote, check=True, timeout=12):
        result = original(key_path, remote, check=check, timeout=timeout)
        if remote == "cat /home/dan_smith/user.txt":
            assert result.stdout.strip() == attack.USER_PROBE, "User Flag did not match the immutable release"
            root_denied = original(key_path, "test ! -r /root/root.txt", check=False)
            assert root_denied.returncode == 0, "dan_smith unexpectedly has read access to the Root Flag"
            print("PASS: exact User Flag retrieved; dan_smith cannot read the Root Flag", flush=True)
            raise StopAtStage()
        return result
    attack.dan_ssh = stop_after_user_flag

try:
    attack.main()
except StopAtStage:
    if STAGE == "web":
        print("SHARED WEB CHALLENGE ACCEPTED", flush=True)
    elif STAGE == "user":
        print("SHARED USER CHALLENGE ACCEPTED", flush=True)
    sys.exit(0)
