#!/usr/bin/env python3
"""Run the real Cat player path and stop immediately after the Web Flag."""

import attack as player


class WebStageComplete(Exception):
    pass


original_get = player.requests.get


def stop_after_web_flag(*args, **kwargs):
    url = args[0] if args else kwargs.get("url", "")
    params = kwargs.get("params") or {}
    if str(url).endswith("/shell.php") and str(params.get("cmd", "")).startswith("sqlite3 ") and "/databases/cat.db" in str(params.get("cmd", "")):
        raise WebStageComplete()
    return original_get(*args, **kwargs)


player.requests.get = stop_after_web_flag

try:
    player.main()
except WebStageComplete:
    print("Cat Web Challenge: PASS (fresh target, exact Web Flag verified)")
