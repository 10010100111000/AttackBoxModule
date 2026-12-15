#!/usr/bin/env python3
"""Run one focused Shared Challenge from a fresh public entry point."""
import builtins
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
        return response
    attack.raw_cookie_request = stop_after_web_flag

original_print = builtins.print
def stage_print(*args, **kwargs):
    original_print(*args, **kwargs)
    message = " ".join(str(value) for value in args)
    if STAGE == "user" and message.startswith("PASS: scheduled IPython startup crossed james_mason -> dan_smith;"):
        raise StopAtStage()
builtins.print = stage_print

try:
    attack.main()
except StopAtStage:
    if STAGE == "web":
        original_print("SHARED WEB CHALLENGE ACCEPTED", flush=True)
    elif STAGE == "user":
        original_print("SHARED USER CHALLENGE ACCEPTED", flush=True)
    sys.exit(0)
finally:
    builtins.print = original_print
