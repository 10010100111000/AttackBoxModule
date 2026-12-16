#!/usr/bin/env python3
"""Run the Caption player chain and stop after the cumulative User checkpoint."""

import player_e2e as player


class UserStageComplete(Exception):
    pass


original_popen = player.subprocess.Popen


def stop_before_root_tunnel(*args, **kwargs):
    command = args[0] if args else kwargs.get("args")
    if isinstance(command, (list, tuple)) and "19090:127.0.0.1:9090" in command:
        raise UserStageComplete()
    return original_popen(*args, **kwargs)


player.subprocess.Popen = stop_before_root_tunnel

try:
    player.main()
except UserStageComplete:
    print("Caption User Challenge: PASS (fresh target, Web + Proxy + User Flags verified)")
