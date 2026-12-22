#!/usr/bin/env python3
"""Validate Heal's real service versions, process identities, flags, and HTTP surfaces."""

import base64
import json
import os
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
FLAGS = json.loads((ROOT / "labs/heal/flags/releases/0.1.0.json").read_text())["flags"]
CONTAINER = os.environ.get("HEAL_CONTAINER", "heal-e2e")


def run(*args):
    result = subprocess.run(args, text=True, capture_output=True, timeout=20)
    if result.returncode != 0:
        raise AssertionError("Command failed: " + " ".join(args) + "\n" + result.stderr[-1000:])
    return result.stdout.strip()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    consul_version = run("docker", "exec", CONTAINER, "consul", "version")
    require("1.19.2" in consul_version, "Consul version is not 1.19.2")

    consul_process = run("docker", "exec", CONTAINER, "ps", "-C", "consul", "-o", "user=")
    require(consul_process.strip() == "root", "Consul agent is not running as root")

    consul_config = run("docker", "exec", CONTAINER, "cat", "/etc/consul.d/heal.hcl")
    require("enable_script_checks = true" in consul_config, "Consul script checks are disabled")
    require('acl_datacenter = "heal-server"' in consul_config, "Consul ACL datacenter setting is missing")
    require('acl_default_policy = "allow"' in consul_config, "Consul ACL default policy is not allow")
    encrypt_line = next(
        (line.strip() for line in consul_config.splitlines() if line.strip().startswith("encrypt =")),
        "",
    )
    require(bool(encrypt_line), "Consul gossip encryption key is missing")
    encrypt_key = encrypt_line.split("=", 1)[1].strip().strip('"')
    require(len(base64.b64decode(encrypt_key, validate=True)) == 32,
            "Consul gossip encryption key is not a valid 32-byte base64 key")

    agent = json.loads(run("docker", "exec", CONTAINER, "curl", "-fsS", "http://127.0.0.1:8500/v1/agent/self"))
    require("1.19.2" in agent.get("Config", {}).get("Version", ""), "Consul Agent API reports the wrong version")

    php_version = run("docker", "exec", CONTAINER, "php", "-r", "echo PHP_VERSION;")
    require(php_version.startswith("8.1."), "LimeSurvey PHP runtime is not PHP 8.1")

    version_file = run("docker", "exec", CONTAINER, "cat", "/var/www/limesurvey/application/config/version.php")
    require("'6.6.4'" in version_file, "LimeSurvey source is not version 6.6.4")

    web_flag = run("docker", "exec", "--user", "www-data", CONTAINER, "cat", "/var/lib/ttp/heal/web.txt")
    user_flag = run("docker", "exec", "--user", "ron", CONTAINER, "cat", "/home/ron/user.txt")
    root_flag = run("docker", "exec", CONTAINER, "cat", "/root/root.txt")
    require(web_flag == FLAGS["web"], "Web Flag differs from the release manifest")
    require(user_flag == FLAGS["user"], "User Flag differs from the release manifest")
    require(root_flag == FLAGS["root"], "Root Flag differs from the release manifest")

    homepage = requests.get("http://127.0.0.1/", headers={"Host": "heal.ttp"}, timeout=20)
    api = requests.get("http://127.0.0.1/", headers={"Host": "api.heal.ttp"}, timeout=20)
    survey = requests.get("http://127.0.0.1/", headers={"Host": "take-survey.heal.ttp"}, timeout=30)
    require(homepage.status_code == 200 and "Fast Resume Builder" in homepage.text, "Frontend HTTP host failed")
    require(api.status_code == 200 and "Rails version" in api.text, "Rails API HTTP host failed")
    require(survey.status_code == 200, "LimeSurvey HTTP host failed")

    print("PASS: Ubuntu target service layout, LimeSurvey 6.6.4, Consul 1.19.2, root-owned script-check configuration, all three Flag files, and three HTTP hosts.")


if __name__ == "__main__":
    main()
