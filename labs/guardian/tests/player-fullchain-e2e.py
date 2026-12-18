#!/usr/bin/env python3
from __future__ import annotations

import importlib.util


def load_player_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load player acceptance module: " + path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


player_xss = load_player_module("guardian_player_xss", "/tests/player-xss-browser-e2e.py")
player_privilege = load_player_module("guardian_player_privilege", "/tests/player-privilege-e2e.py")


def main() -> None:
    player_xss.PORTAL = player_xss.discover_portal()
    player_privilege.PORTAL = player_xss.PORTAL
    server = player_xss.start_beacon()
    try:
        student = player_xss.login_student()
        gitea_password = player_xss.recover_gitea_password(student)
        player_xss.GITEA = player_xss.discover_gitea_host(student)
        player_privilege.GITEA = player_xss.GITEA
        jamil_password = player_privilege.recover_jamil_password(gitea_password)
        lecturer = player_xss.recover_lecturer_session(student)
        admin = player_xss.create_admin_through_browser_review(lecturer, gitea_password)
        player_xss.obtain_web_identity_flag(admin)
        player_privilege.run_privilege_stages(jamil_password)
        print("Guardian independent seven-Flag full-chain E2E passed", flush=True)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
