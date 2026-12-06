#!/usr/bin/env python3
import os
import secrets
import shutil
import subprocess
import time
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8080"
AUTH = ("root", "root")
HOME = Path("/home/gitbucket")
WAR = Path("/opt/gitbucket/gitbucket.war")
SOURCE = Path("/src")
WORK = Path("/tmp/caption-seed")
PORTAL_SOURCE = SOURCE / "portal"
LOGSERVICE_SOURCE = SOURCE / "logservice"
PROCESS = None


def run(command, cwd=None, env=None):
    subprocess.run(
        command,
        cwd=cwd,
        env=env,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def wait_for_gitbucket():
    for _ in range(180):
        try:
            response = requests.get(BASE + "/", timeout=2)
            if response.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(1)
    raise RuntimeError("GitBucket did not become ready")


def create_repository(name):
    response = requests.post(
        BASE + "/api/v3/user/repos",
        auth=AUTH,
        json={"name": name, "private": False, "auto_init": False},
        headers={"Accept": "application/vnd.github+json"},
        timeout=15,
    )
    if response.status_code not in (200, 201):
        raise RuntimeError(
            "GitBucket repository creation failed: %s %s"
            % (response.status_code, response.text[:500])
        )
    data = response.json()
    return data.get("clone_url") or (BASE + "/git/root/" + name + ".git")


def git_env():
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Caption Network Operations",
        "GIT_AUTHOR_EMAIL": "netops@caption.ttp",
        "GIT_COMMITTER_NAME": "Caption Network Operations",
        "GIT_COMMITTER_EMAIL": "netops@caption.ttp",
        "GIT_TERMINAL_PROMPT": "0",
    })
    return env


def authenticated_url(url):
    return url.replace("http://", "http://root:root@", 1)


def push_portal(clone_url):
    work = WORK / "Caption-Portal"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    shutil.copytree(PORTAL_SOURCE, work, dirs_exist_ok=True)

    current = work / "config" / "haproxy" / "haproxy.cfg"
    initial = work / "config" / "haproxy" / "haproxy.initial.cfg"
    patched_content = current.read_text(encoding="utf-8")
    current.write_text(initial.read_text(encoding="utf-8"), encoding="utf-8")
    initial.unlink()

    env = git_env()
    run(["git", "init", "-b", "master"], cwd=work, env=env)
    run(["git", "add", "."], cwd=work, env=env)
    run(["git", "commit", "-m", "Initial Caption portal configuration"], cwd=work, env=env)

    current.write_text(patched_content, encoding="utf-8")
    run(["git", "add", "-A"], cwd=work, env=env)
    run(["git", "commit", "-m", "Patch HAProxy access control"], cwd=work, env=env)
    run(["git", "remote", "add", "origin", authenticated_url(clone_url)], cwd=work, env=env)
    run(["git", "push", "-u", "origin", "master"], cwd=work, env=env)


def push_logservice(clone_url):
    work = WORK / "Logservice"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    shutil.copytree(LOGSERVICE_SOURCE, work, dirs_exist_ok=True)
    run(["thrift", "--gen", "go", "-out", ".", "log_service.thrift"], cwd=work)
    (work / "README.md").write_text(
        "# Logservice\n\n"
        "Caption Networks internal log processing service.\n"
        "The service exposes a Thrift RPC interface on 127.0.0.1:9090.\n",
        encoding="utf-8",
    )
    env = git_env()
    run(["git", "init", "-b", "master"], cwd=work, env=env)
    run(["git", "add", "."], cwd=work, env=env)
    run(["git", "commit", "-m", "Add Go Thrift log processing service"], cwd=work, env=env)
    run(["git", "remote", "add", "origin", authenticated_url(clone_url)], cwd=work, env=env)
    run(["git", "push", "-u", "origin", "master"], cwd=work, env=env)


def change_default_root_password(new_password):
    session = requests.Session()
    response = session.post(
        BASE + "/signin",
        data={"userName": "root", "password": "root"},
        allow_redirects=True,
        timeout=15,
    )
    if response.status_code >= 400:
        raise RuntimeError("Unable to sign in to the initial GitBucket account")

    edit_page = session.get(BASE + "/root/_edit", timeout=15)
    if edit_page.status_code != 200 or 'name="fullName"' not in edit_page.text:
        raise RuntimeError("GitBucket account edit page was not available")

    payload = {
        "password": new_password,
        "fullName": "Network Operations",
        "mailAddress": "root@caption.ttp",
        "url": "",
        "description": "",
    }
    updated = session.post(
        BASE + "/root/_edit",
        data=payload,
        allow_redirects=True,
        timeout=15,
    )
    if updated.status_code >= 400:
        raise RuntimeError("GitBucket did not accept the administrator password update")

    old_login = requests.get(BASE + "/api/v3/user", auth=("root", "root"), timeout=10)
    new_login = requests.get(BASE + "/api/v3/user", auth=("root", new_password), timeout=10)
    if old_login.status_code == 200 or new_login.status_code != 200:
        raise RuntimeError("GitBucket default root:root login was not disabled")


def main():
    global PROCESS
    HOME.mkdir(parents=True, exist_ok=True)
    (HOME / ".gitbucket").mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["HOME"] = str(HOME)
    PROCESS = subprocess.Popen(
        [
            "java", "-Xms128m", "-Xmx640m",
            "-Duser.home=" + str(HOME),
            "-jar", str(WAR),
            "--host=127.0.0.1", "--port=8080",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )

    try:
        wait_for_gitbucket()
        root_login = requests.get(BASE + "/api/v3/user", auth=AUTH, timeout=10)
        if root_login.status_code != 200:
            raise RuntimeError("GitBucket initial root:root login is not available for repository seeding")

        portal_url = create_repository("Caption-Portal")
        logservice_url = create_repository("Logservice")
        push_portal(portal_url)
        push_logservice(logservice_url)

        public_repo = requests.get(BASE + "/root/Caption-Portal", timeout=10)
        if public_repo.status_code != 200:
            raise RuntimeError("Caption-Portal repository is not publicly readable")

        clone_test = WORK / "clone-check"
        run(["git", "clone", BASE + "/git/root/Caption-Portal.git", str(clone_test)])
        history = subprocess.check_output(
            ["git", "log", "--oneline", "--all"],
            cwd=clone_test,
            text=True,
        )
        if "Initial Caption portal configuration" not in history:
            raise RuntimeError("Caption-Portal commit history was not preserved")

        # The target's public repositories remain readable, but the default
        # GitBucket administrator password is no longer valid after seeding.
        change_default_root_password(secrets.token_urlsafe(24))

        output = Path("/seed-output")
        output.mkdir(parents=True, exist_ok=True)
        (output / "portal.env").write_text(
            "CAPTION_JWT_SECRET=" + os.urandom(32).hex() + "\n"
            "CAPTION_DB=/var/lib/caption/portal.db\n"
            "CAPTION_FLAG_DIR=/opt/caption/flags\n",
            encoding="utf-8",
        )
    finally:
        if PROCESS:
            PROCESS.terminate()
            try:
                PROCESS.wait(timeout=20)
            except subprocess.TimeoutExpired:
                PROCESS.kill()
                PROCESS.wait(timeout=5)


if __name__ == "__main__":
    main()
