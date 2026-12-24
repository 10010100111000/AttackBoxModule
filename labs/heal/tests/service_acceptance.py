#!/usr/bin/env python3
"""Validate Heal's real service versions, process identities, flags, and HTTP surfaces."""

import base64
import json
import os
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
FLAGS = json.loads((ROOT / "labs/heal/flags/releases/0.1.0.json").read_text(encoding="utf-8"))["flags"]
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
    syslog_process = run("docker", "exec", CONTAINER, "pgrep", "-x", "rsyslogd")
    require(bool(syslog_process), "The original Consul syslog dependency is not running")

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
    require(
        agent.get("Config", {}).get("NodeName") == "consul-01",
        "Consul Agent node_name does not match the original consul-01 process argument",
    )
    run("docker", "exec", CONTAINER, "curl", "-fsS", "http://127.0.0.1:8500/ui/")
    catalog = json.loads(run("docker", "exec", CONTAINER, "curl", "-fsS", "http://127.0.0.1:8500/v1/catalog/services"))
    expected_catalog = {"Heal React APP", "PostgreSQL", "Ruby API service", "consul"}
    require(
        set(catalog) == expected_catalog,
        "Consul Catalog does not match the four services observed on the original Heal host: "
        + repr(sorted(catalog)),
    )
    agent_services = json.loads(
        run("docker", "exec", CONTAINER, "curl", "-fsS", "http://127.0.0.1:8500/v1/agent/services")
    )
    expected_services = {
        "Heal React APP": ("heal-react-app", 3000),
        "PostgreSQL": ("postgresql", 5432),
        "Ruby API service": ("ruby-api-service", 3001),
    }
    for name, (service_id, port) in expected_services.items():
        registration = next(
            (item for item in agent_services.values() if item.get("Service") == name),
            None,
        )
        require(registration is not None, "Consul Agent has no local registration for " + name)
        require(
            registration.get("ID") == service_id
            and registration.get("Address") == "127.0.0.1"
            and registration.get("Port") == port,
            "Consul registration for " + name + " does not match the original loopback service port",
        )

    rails_root = run(
        "docker",
        "exec",
        CONTAINER,
        "runuser",
        "-u",
        "ralph",
        "--",
        "bash",
        "-lc",
        "cd /home/ralph/resume_api && RAILS_ENV=development bundle exec ./bin/rails runner 'puts Rails.root'",
    )
    require(
        rails_root.strip() == "/home/ralph/resume_api",
        "Rails API is not rooted at the original /home/ralph/resume_api path: " + rails_root.strip(),
    )
    rails_env = run(
        "docker",
        "exec",
        CONTAINER,
        "runuser",
        "-u",
        "ralph",
        "--",
        "bash",
        "-lc",
        "cd /home/ralph/resume_api && RAILS_ENV=development bundle exec ./bin/rails runner 'puts Rails.env'",
    )
    require(rails_env == "development", "Original Rails development environment is not active")
    runtime_versions = run(
        "docker",
        "exec",
        CONTAINER,
        "runuser",
        "-u",
        "ralph",
        "--",
        "bash",
        "-lc",
        "cd /home/ralph/resume_api && RAILS_ENV=development bundle exec ruby -e 'require \"rails\"; require \"sqlite3\"; require \"rexml/document\"; require \"imgkit\"; puts RUBY_VERSION; puts Rails.version; puts SQLite3::SQLITE_VERSION; puts SQLite3::SQLITE_LOADED_VERSION; puts Gem.loaded_specs.fetch(\"puma\").version; puts Gem.loaded_specs.fetch(\"rexml\").version; puts IMGKit::VERSION'",
    ).splitlines()
    require(
        runtime_versions == ["3.3.5", "7.1.4", "3.45.2", "3.45.2", "6.4.3", "3.3.6", "1.6.3"],
        "Ruby, Rails, SQLite, Puma, or REXML runtime version differs from the original machine baseline: "
        + repr(runtime_versions),
    )

    test_database = "/home/ralph/resume_api/storage/test.sqlite3"
    test_schema = run(
        "docker", "exec", CONTAINER, "sqlite3", test_database,
        "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name IN ('users','token_blacklists');",
    )
    test_users = run("docker", "exec", CONTAINER, "sqlite3", test_database, "SELECT COUNT(*) FROM users;")
    test_blacklists = run("docker", "exec", CONTAINER, "sqlite3", test_database, "SELECT COUNT(*) FROM token_blacklists;")
    require(test_schema == "2", "Rails test.sqlite3 does not contain the original schema")
    require(test_users == "0" and test_blacklists == "0", "Rails test.sqlite3 must remain empty and unseeded")

    image_renderer = run("docker", "exec", CONTAINER, "wkhtmltoimage", "--version")
    require("0.12.6" in image_renderer, "IMGKit wkhtmltoimage runtime is not the Jammy 0.12.6 binary")
    xvfb_process = run("docker", "exec", CONTAINER, "pgrep", "-af", "Xvfb")
    require(bool(xvfb_process), "Rails IMGKit renderer has no active virtual X display")

    php_version = run("docker", "exec", CONTAINER, "php", "-r", "echo PHP_VERSION;")
    require(php_version.startswith("8.1."), "LimeSurvey PHP runtime is not PHP 8.1")
    fpm_process = run("docker", "exec", CONTAINER, "pgrep", "-x", "php-fpm8.1")
    require(bool(fpm_process), "LimeSurvey is not served by PHP 8.1-FPM")

    version_file = run("docker", "exec", CONTAINER, "cat", "/var/www/limesurvey/application/config/version.php")
    require("'6.6.4'" in version_file, "LimeSurvey source is not version 6.6.4")

    # Internal checks validate placement and permissions. Web/User Flag values
    # are checked through the player path; Root Flag content is checked out of band
    # here because attack_chain.py separately proves the SUID Bash identity transition.
    bash_meta = run("docker", "exec", CONTAINER, "stat", "-c", "%U:%G %a", "/bin/bash")
    require(bash_meta == "root:root 755", "Bash must not start with the SUID bit set")

    web_meta = run("docker", "exec", CONTAINER, "stat", "-c", "%U:%G %a", "/var/lib/ttp/heal/web.txt")
    user_meta = run("docker", "exec", CONTAINER, "stat", "-c", "%U:%G %a", "/home/ron/user.txt")
    root_meta = run("docker", "exec", CONTAINER, "stat", "-c", "%U:%G %a", "/root/root.txt")
    root_value = run("docker", "exec", CONTAINER, "cat", "/root/root.txt")
    require(web_meta == "www-data:www-data 640", "Web Flag ownership or mode is incorrect")
    require(user_meta == "ron:ron 600", "User Flag ownership or mode is incorrect")
    require(root_meta == "root:root 600", "Root Flag ownership or mode is incorrect")
    # This is an out-of-band fixture-integrity check only; player-path root
    # acquisition is independently proved by the SUID Bash test.
    require(root_value == FLAGS["root"], "Root Flag contents differ from the immutable release manifest")

    homepage = requests.get("http://127.0.0.1/", headers={"Host": "heal.ttp"}, timeout=20)
    api = requests.get("http://127.0.0.1/", headers={"Host": "api.heal.ttp"}, timeout=20)
    survey_session = requests.Session()
    survey = survey_session.get("http://127.0.0.1/", headers={"Host": "take-survey.heal.ttp"}, timeout=30)
    require(homepage.status_code == 200 and "Fast Resume Builder" in homepage.text, "Frontend HTTP host failed")
    require(
        api.status_code == 200
        and "Rails version" in api.text
        and "Ruby version" in api.text,
        "Rails API did not render the native Rails welcome page",
    )
    rails_info = requests.get(
        "http://127.0.0.1/rails/info/properties",
        headers={"Host": "api.heal.ttp"},
        timeout=20,
    )
    require(
        rails_info.status_code == 200 and "development" in rails_info.text,
        "Rails development info route was not available",
    )
    require(survey.status_code == 200 and "LimeSurvey" in survey.text, "LimeSurvey HTTP host failed")
    survey_cookie_names = set(survey_session.cookies.keys())
    require(
        any(name.startswith("LS-") for name in survey_cookie_names),
        "LimeSurvey public survey route did not retain its original session cookie: "
        + repr(sorted(survey_cookie_names)),
    )
    authdb_active = run(
        "docker", "exec", CONTAINER, "runuser", "-u", "postgres", "--", "psql", "-XAt",
        "-d", "survey", "-c",
        "SELECT COUNT(*) FROM lime_plugins WHERE name='Authdb' AND active=1;",
    )
    require(authdb_active == "1", "LimeSurvey's built-in Authdb authentication plugin is not active")
    question_count = run(
        "docker", "exec", CONTAINER, "runuser", "-u", "postgres", "--", "psql", "-XAt",
        "-d", "survey", "-c",
        "SELECT COUNT(*) FROM lime_questions WHERE sid=552933;",
    )
    original_question = run(
        "docker", "exec", CONTAINER, "runuser", "-u", "postgres", "--", "psql", "-XAt",
        "-d", "survey", "-c",
        "SELECT COUNT(*) FROM lime_questions q JOIN lime_question_l10ns ql ON ql.qid=q.qid WHERE q.sid=552933 AND q.gid=2 AND q.qid=2 AND q.type='X' AND ql.language='en' AND ql.question='What features can we add more to make the webapp more usable by its users?';",
    )
    require(question_count == "1" and original_question == "1",
            "LimeSurvey does not contain the original single display-only question")

    print("PASS: Ubuntu target service layout, LimeSurvey 6.6.4, Consul 1.19.2, root-owned script-check configuration, all three Flag files, and three HTTP hosts.")


if __name__ == "__main__":
    main()
