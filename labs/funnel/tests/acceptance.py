#!/usr/bin/env python3
"""Network-only acceptance for the disposable Funnel training fixture.

Only the fixed container alias on the internal CI network is supported.
This is not a general-purpose network or credential testing utility.
"""
from __future__ import annotations

import ftplib
import os
import re
import socket
import subprocess
import tempfile
import time
from email.parser import Parser
from email.utils import getaddresses
from pathlib import Path

TARGET = "funnel-target"
EXPECTED = os.environ["EXPECTED_FLAG"]
LOCAL_PORT = 15432


def run(command, *, timeout=20, check=True, env=None):
    return subprocess.run(
        command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        timeout=timeout, check=check, env=env,
    )


def ftp_retrieve(name):
    with ftplib.FTP() as ftp:
        ftp.connect(TARGET, 21, timeout=10)
        ftp.login()
        ftp.cwd("mail_backup")
        chunks = []
        ftp.retrbinary(f"RETR {name}", chunks.append)
        return b"".join(chunks)


def read_fixture_documents():
    with ftplib.FTP() as ftp:
        ftp.connect(TARGET, 21, timeout=10)
        assert ftp.getwelcome().startswith("220 (vsFTPd 3.0.3)"), ftp.getwelcome()
        assert ftp.login().startswith("230"), "Anonymous FTP login failed"
        listing = []
        ftp.retrlines("LIST", listing.append)
        assert any("mail_backup" in line for line in listing), "Backup directory missing"
        ftp.cwd("mail_backup")
        names = ftp.nlst()
        assert "welcome_28112022" in names and "password_policy.pdf" in names
    print("PASS: FTP greeting, anonymous access and expected public training documents")

    message = Parser().parsestr(ftp_retrieve("welcome_28112022").decode("utf-8"))
    recipients = getaddresses(message.get_all("To", []))
    candidates = []
    for _, address in recipients:
        local, sep, domain = address.rpartition("@")
        assert sep and domain == "funnel.htb", "Unexpected training email domain"
        assert re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", local), "Invalid fixture account name"
        if local not in candidates:
            candidates.append(local)
    assert len(candidates) == 5, "Expected five distinct fixture recipients"

    with tempfile.TemporaryDirectory(prefix="funnel-accept-") as tmp:
        pdf_path = Path(tmp) / "password_policy.pdf"
        pdf_path.write_bytes(ftp_retrieve("password_policy.pdf"))
        pdf_text = run(["pdftotext", str(pdf_path), "-"]).stdout
        match = re.search(r"Default password for new starters:\s*(\S+)", pdf_text)
        assert match, "Default credential statement missing from fixture PDF"
        password = match.group(1)
    print("PASS: five unique training identities parsed from the To header; PDF policy parsed")
    return candidates, password


def wait_for_tunnel(process):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("The fixture SSH forwarding process exited")
        try:
            with socket.create_connection(("127.0.0.1", LOCAL_PORT), timeout=1):
                return
        except OSError:
            time.sleep(0.25)
    raise TimeoutError("Fixture forwarding endpoint did not become ready")


def main():
    assert os.environ.get("TARGET", TARGET) == TARGET, "Only the isolated Funnel fixture is allowed"
    candidates, password = read_fixture_documents()

    ssh_base = [
        "sshpass", "-e", "ssh", "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=5",
        "-o", "LogLevel=ERROR", "-o", "PreferredAuthentications=password",
        "-o", "PubkeyAuthentication=no", "-o", "NumberOfPasswordPrompts=1",
    ]
    ssh_env = dict(os.environ, SSHPASS=password)
    negative = run(
        ssh_base + [f"{candidates[0]}@{TARGET}", "id -un"],
        env=dict(os.environ, SSHPASS="incorrect-fixture-test-value"),
        check=False, timeout=15,
    )
    assert negative.returncode != 0, "Incorrect fixture credential was accepted"

    # Reproduce the player's password spray across every identity extracted
    # from the welcome email instead of selecting Christine in the harness.
    successful_identities = []
    for candidate in candidates:
        attempt = run(
            ssh_base + [f"{candidate}@{TARGET}", "id -un"],
            env=ssh_env, check=False, timeout=15,
        )
        if attempt.returncode == 0:
            assert attempt.stdout.strip() == candidate, attempt.stdout
            successful_identities.append(candidate)
    assert successful_identities == ["christine"], successful_identities
    selected = successful_identities[0]
    print("PASS: password policy and welcome email identify the only SSH account accepting the default password")

    # The unprivileged account cannot execute the local PostgreSQL client;
    # the database is intentionally reached through SSH local forwarding.
    local_psql = run(
        ssh_base + [f"{selected}@{TARGET}", "psql --version"],
        env=ssh_env, check=False, timeout=15,
    )
    assert local_psql.returncode != 0, "Christine unexpectedly has an executable local psql client"

    listener = run(
        ssh_base + [f"{selected}@{TARGET}", "ss -H -ltn"], env=ssh_env,
    ).stdout
    assert any("127.0.0.1:5432" in line.split() for line in listener.splitlines())
    print("PASS: ordinary authenticated account observes the loopback database listener")
    try:
        with socket.create_connection((TARGET, 5432), timeout=3):
            raise AssertionError("Database unexpectedly accepts a direct peer connection")
    except ConnectionRefusedError:
        pass
    print("PASS: direct peer database connection refused")

    tunnel = subprocess.Popen(
        ssh_base + ["-N", "-o", "ExitOnForwardFailure=yes",
                    "-L", f"127.0.0.1:{LOCAL_PORT}:127.0.0.1:5432",
                    f"{selected}@{TARGET}"],
        env=ssh_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_tunnel(tunnel)
        pg_env = dict(os.environ, PGPASSWORD=password)

        def query(database, statement):
            return run(
                ["psql", "-X", "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1",
                 "-p", str(LOCAL_PORT), "-U", selected, "-d", database,
                 "-Atc", statement],
                env=pg_env, timeout=15,
            ).stdout.strip()

        assert query(selected, "SELECT current_user") == selected
        assert 150000 <= int(query(selected, "SHOW server_version_num")) < 160000
        print("PASS: forwarded connection authenticates to PostgreSQL 15 as the fixture role")
        databases = query(selected, "SELECT datname FROM pg_database WHERE datallowconn AND NOT datistemplate")
        assert "secrets" in databases.splitlines(), "Expected business database missing"
        tables = query("secrets", "SELECT tablename FROM pg_tables WHERE schemaname='public'")
        assert "flag" in tables.splitlines(), "Expected training data table missing"
        print("PASS: authenticated client observes the expected database and data table")
        actual = query("secrets", "SELECT value FROM public.flag")
        assert actual == EXPECTED, "Database Flag does not match the committed release"
        print("PASS: database Flag matches the committed release without printing its value")
        print("Funnel document, identity, service-boundary and network acceptance: PASS")
    finally:
        tunnel.terminate()
        try:
            tunnel.wait(timeout=3)
        except subprocess.TimeoutExpired:
            tunnel.kill()
            tunnel.wait(timeout=3)


if __name__ == "__main__":
    main()
