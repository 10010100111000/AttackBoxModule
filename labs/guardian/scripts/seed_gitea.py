#!/usr/bin/env python3
from __future__ import annotations
import base64
import json
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:3000"
USERNAME = "jamil.enockson"
PASSWORD = "DHsNnk3V503"
SOURCE_PORTAL = Path("/var/www/portal")
SOURCE_LANDING = Path("/var/www/guardian")
DOMAIN = os.environ.get("GUARDIAN_DOMAIN", "").strip().lower()
if DOMAIN != "trytopwn.test":
    raise RuntimeError("GUARDIAN_DOMAIN must be trytopwn.test")
PORTAL_REPO = "portal.guardian." + DOMAIN
LANDING_REPO = "guardian." + DOMAIN

def request(path: str, method: str = "GET", payload=None):
    auth = base64.b64encode((USERNAME + ":" + PASSWORD).encode()).decode()
    headers = {"Authorization": "Basic " + auth, "Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            body = response.read()
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read()
        try:
            parsed = json.loads(body) if body else {}
        except Exception:
            parsed = {}
        return exc.code, parsed

def ensure_org():
    status, _ = request("/api/v1/orgs/Guardian")
    if status == 404:
        status, _ = request("/api/v1/orgs", "POST", {
            "username": "Guardian",
            "visibility": "public",
            "repo_admin_change_team_access": True
        })
        if status not in (201, 409):
            raise RuntimeError("Gitea organization creation failed: " + str(status))

def ensure_repo(name: str, description: str, private: bool = True):
    status, _ = request("/api/v1/repos/Guardian/" + name)
    if status == 404:
        status, _ = request("/api/v1/orgs/Guardian/repos", "POST", {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": False,
            "default_branch": "main"
        })
        if status not in (201, 409):
            raise RuntimeError("Gitea repository creation failed: " + name)

def git(args, cwd: Path, env: dict):
    subprocess.run(args, cwd=str(cwd), env=env, check=True, capture_output=True, text=True)

def push_repo(name: str, description: str, source: Path, excluded=None, private: bool = True):
    ensure_repo(name, description, private=private)
    remote = "http://" + USERNAME + ":" + PASSWORD + "@127.0.0.1:3000/Guardian/" + name + ".git"
    with tempfile.TemporaryDirectory(prefix="guardian-gitea-") as temp:
        work = Path(temp)
        shutil.copytree(source, work, dirs_exist_ok=True, ignore=excluded)
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"
        git(["git", "init", "--initial-branch=main"], work, env)
        git(["git", "config", "user.name", USERNAME], work, env)
        git(["git", "config", "user.email", "jamil.enockson@guardian." + DOMAIN], work, env)
        git(["git", "add", "-A"], work, env)
        git(["git", "commit", "-m", "Initial university portal source snapshot"], work, env)
        refs = subprocess.run(["git", "ls-remote", remote], env=env, check=True, capture_output=True, text=True)
        if not refs.stdout.strip():
            git(["git", "push", remote, "HEAD:main"], work, env)

def main():
    ensure_org()
    push_repo(PORTAL_REPO, "Guardian University student portal source and configuration", SOURCE_PORTAL,
              shutil.ignore_patterns("vendor", "attachment_uploads", "*.log", ".git"))
    push_repo(LANDING_REPO, "Guardian University public landing page", SOURCE_LANDING,
              shutil.ignore_patterns(".git"), private=False)
    print("[guardian] Gitea organization and source repositories are ready", flush=True)

if __name__ == "__main__":
    main()
