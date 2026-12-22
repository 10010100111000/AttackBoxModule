#!/usr/bin/env python3
"""Container engineering checks for PermX: schema/seed, permissions and baseline state."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
FLAGS = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))["flags"]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"[permx-seed] {message}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--container", default="permx-e2e")
    args = parser.parse_args()
    container = args.container

    def docker_exec(*cmd: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            ["docker", "exec", container, *cmd],
            capture_output=True,
            text=True,
        )
        if check and result.returncode != 0:
            raise SystemExit(
                f"[permx-seed] docker exec {' '.join(cmd)} failed rc={result.returncode}\n"
                f"stdout={result.stdout}\nstderr={result.stderr}"
            )
        return result

    def mysql(query: str) -> list[str]:
        result = docker_exec("mysql", "-N", "-B", "-uroot", "chamilo", "-e", query)
        return [line for line in result.stdout.splitlines() if line.strip()]

    counts: dict[str, int] = {}
    for line in mysql(
        "SELECT 'users', COUNT(*) FROM users "
        "UNION ALL SELECT 'courses', COUNT(*) FROM courses "
        "UNION ALL SELECT 'enrollments', COUNT(*) FROM enrollments "
        "UNION ALL SELECT 'announcements', COUNT(*) FROM announcements "
        "UNION ALL SELECT 'documents', COUNT(*) FROM documents "
        "UNION ALL SELECT 'settings', COUNT(*) FROM settings "
        "UNION ALL SELECT 'schema_migrations', COUNT(*) FROM schema_migrations"
    ):
        name, value = line.split("\t")
        counts[name] = int(value)
    expected_counts = {
        "users": 3,
        "courses": 3,
        "enrollments": 8,
        "announcements": 5,
        "documents": 5,
        "settings": 6,
        "schema_migrations": 1,
    }
    require(counts == expected_counts, f"unexpected seed row counts: {counts} != {expected_counts}")

    require(mysql("SELECT version FROM schema_migrations") == ["0.1.0"], "schema_migrations version is not 0.1.0")
    require(
        mysql("SELECT username, role, status FROM users ORDER BY id")
        == ["admin\tadmin\t1", "teacher\tteacher\t1", "student\tstudent\t1"],
        "seed users do not match expected rows",
    )
    hashes = mysql("SELECT password_hash FROM users ORDER BY id")
    require(len(hashes) == 3 and all(h.startswith("$2y$") for h in hashes), "seed user password hashes are not bcrypt")
    require(mysql("SELECT code FROM courses ORDER BY id") == ["NET101", "WEB202", "EDU110"], "course seed mismatch")
    enrollments = mysql(
        "SELECT u.username, c.code FROM enrollments e "
        "JOIN users u ON u.id = e.user_id JOIN courses c ON c.id = e.course_id "
        "ORDER BY u.id, c.id"
    )
    require(
        enrollments
        == [
            "admin\tNET101",
            "admin\tWEB202",
            "admin\tEDU110",
            "teacher\tNET101",
            "teacher\tWEB202",
            "teacher\tEDU110",
            "student\tNET101",
            "student\tWEB202",
        ],
        f"enrollment seed mismatch: {enrollments}",
    )
    settings = dict(line.split("\t", 1) for line in mysql("SELECT name, value FROM settings ORDER BY name"))
    require(
        settings
        == {
            "platform": "Chamilo",
            "platform_version": "1.11.24",
            "seed_version": "0.1.0",
            "site_name": "PermX Online Campus",
            "support_email": "admin@permx.trytopwn.test",
            "support_name": "Davis Miller",
        },
        f"settings seed mismatch: {settings}",
    )
    announcement_titles = mysql("SELECT title FROM announcements ORDER BY id")
    require(any("Network Security Fundamentals" in title for title in announcement_titles), "announcement seed missing")
    require("NET101 Syllabus" in mysql("SELECT title FROM documents ORDER BY id"), "document seed missing")

    stat_script = " && ".join(
        f"stat -c '%U:%G:%a %n' {path}"
        for path in (
            "/var/www/.private",
            "/var/www/.private/service.flag",
            "/home/mtz",
            "/home/mtz/user.txt",
            "/root",
            "/root/root.txt",
            "/var/www/chamilo/app/config/configuration.php",
            "/var/www/chamilo/main/inc/lib/javascript/bigupload/files",
            "/var/www/chamilo/var/tmp",
            "/opt/acl.sh",
            "/opt/permx/reset.sh",
            "/etc/sudoers",
            "/etc/cron.d/permx-cleanup",
            "/root/backup/sudoers",
            "/root/backup/shadow",
        )
    )
    stat_lines = docker_exec("sh", "-ec", stat_script).stdout.strip().splitlines()
    stats = {line.rsplit(" ", 1)[1]: line.rsplit(" ", 1)[0] for line in stat_lines}
    expected_stats = {
        "/var/www/.private": "www-data:www-data:700",
        "/var/www/.private/service.flag": "www-data:www-data:400",
        "/home/mtz": "mtz:mtz:750",
        "/home/mtz/user.txt": "root:mtz:440",
        "/root": "root:root:700",
        "/root/root.txt": "root:root:600",
        "/var/www/chamilo/app/config/configuration.php": "root:www-data:640",
        "/var/www/chamilo/main/inc/lib/javascript/bigupload/files": "www-data:www-data:775",
        "/var/www/chamilo/var/tmp": "www-data:www-data:775",
        "/opt/acl.sh": "root:root:755",
        "/opt/permx/reset.sh": "root:root:755",
        "/etc/sudoers": "root:root:440",
        "/etc/cron.d/permx-cleanup": "root:root:644",
        "/root/backup/sudoers": "root:root:440",
        "/root/backup/shadow": "root:root:600",
    }
    for path, expected in expected_stats.items():
        require(stats.get(path) == expected, f"unexpected stat for {path}: {stats.get(path)!r}, expected {expected!r}")

    for flag_key, path in (
        ("www_data", "/var/www/.private/service.flag"),
        ("user", "/home/mtz/user.txt"),
        ("root", "/root/root.txt"),
    ):
        value = docker_exec("cat", path).stdout.strip()
        require(value == FLAGS[flag_key], f"runtime Flag mismatch at {path}")

    mtz_passwd = docker_exec("getent", "passwd", "mtz").stdout.strip().split(":")
    require(mtz_passwd[2:4] == ["1000", "1000"] and mtz_passwd[6] == "/bin/bash", f"mtz passwd entry unexpected: {mtz_passwd}")
    mtz_shadow = docker_exec("getent", "shadow", "mtz").stdout.strip().split(":")
    require(mtz_shadow[1].startswith("$6$"), "mtz password is not stored as SHA-512 crypt")
    acl_sudoers = docker_exec("grep", "-F", "mtz ALL=(ALL) NOPASSWD: /opt/acl.sh", "/etc/sudoers", check=False)
    require(acl_sudoers.returncode == 0, "mtz sudo rule for /opt/acl.sh is missing")
    broad_sudoers = docker_exec("grep", "-E", r"^mtz ALL=\(ALL(:ALL)?\) NOPASSWD: ALL$", "/etc/sudoers", check=False)
    require(broad_sudoers.returncode != 0, "baseline /etc/sudoers contains an unrestricted mtz sudo rule")

    cron = docker_exec("cat", "/etc/cron.d/permx-cleanup").stdout
    require("*/3 * * * * root /opt/permx/reset.sh" in cron, "cleanup cron schedule is missing")
    for site in ("000-permx-default.conf", "001-permx.conf", "002-lms.conf"):
        docker_exec("test", "-L", f"/etc/apache2/sites-enabled/{site}")

    config = docker_exec("cat", "/var/www/chamilo/app/config/configuration.php").stdout
    require("'db_user' => 'chamilo'" in config and "'db_password' =>" in config, "Chamilo configuration credential is missing")

    listeners = docker_exec("ss", "-lnt").stdout
    require("127.0.0.1:3306" in listeners, "MariaDB is not listening on loopback 3306")
    require("0.0.0.0:3306" not in listeners and "[::]:3306" not in listeners, "MariaDB is listening beyond loopback")
    listeners_ext = docker_exec("ss", "-lnt").stdout
    require("0.0.0.0:80" in listeners_ext or "*:80" in listeners_ext or "[::]:80" in listeners_ext, "Apache is not listening on port 80")
    require("0.0.0.0:22" in listeners_ext or "*:22" in listeners_ext or "[::]:22" in listeners_ext, "sshd is not listening on port 22")

    print("PASS: PermX schema, Seed idempotent baseline, runtime Flags, ownership/modes, sudoers, cron and loopback MariaDB are correct.")


if __name__ == "__main__":
    main()
