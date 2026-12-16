#!/usr/bin/env python3
"""Run the Caption player chain and stop after the Web Flag checkpoint."""

import player_e2e as player


class WebStageComplete(Exception):
    pass


original_h2c_request = player.h2c_request


def web_stage_request(url, cookie, timeout=25):
    if url == "http://caption.ttp/admin/audit":
        response = player.requests.get(
            player.BASE + "/admin/audit",
            headers={"Host": "caption.ttp"},
            cookies={"session": cookie},
            timeout=15,
        )
        if response.status_code != 200:
            raise RuntimeError("administrator audit endpoint did not return HTTP 200")
        return response.text
    if url == "http://caption.ttp/logs":
        raise WebStageComplete()
    return original_h2c_request(url, cookie, timeout=timeout)


player.h2c_request = web_stage_request

try:
    player.main()
except WebStageComplete:
    print("Caption Web Challenge: PASS (fresh target, Web Flag verified)")
