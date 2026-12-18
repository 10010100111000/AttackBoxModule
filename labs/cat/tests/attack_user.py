#!/usr/bin/env python3
"""Run the real Cat player path and stop after the cumulative User Flag."""

import attack as player


class UserStageComplete(Exception):
    pass


original_ssh = player.ssh


def stop_after_user_flag(username, password, command):
    result = original_ssh(username, password, command)
    if username == "axel" and command == "cat /home/axel/user.txt":
        if result.strip() != player.EXPECTED["user"]:
            raise RuntimeError("Axel User Flag did not match the release manifest")
        raise UserStageComplete()
    return result


player.ssh = stop_after_user_flag

try:
    player.main()
except UserStageComplete:
    print("Cat User Challenge: PASS (fresh target, Web + User Flags verified)")
