#!/usr/bin/env python3
"""Functional reconstruction of the custom Charcol 1.0.0 CLI from public behavior."""
from __future__ import annotations

import getpass
import hashlib
import json
import os
import pwd
import re
import shlex
import subprocess
import sys
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path

import pyAesCrypt

CONFIG_DIR = Path("/root/.charcol")
CONFIG_FILE = CONFIG_DIR / ".charcol_config"
JOBS_FILE = CONFIG_DIR / "jobs.json"
BACKUP_DIR = Path("/var/backup")
HELP_TEXT = """Charcol The Backup Suit - Development edition 1.0.0

Charcol is a CLI tool to create encrypted backup zip files.

Shell commands:
  backup -i <paths...> [-o <output_file>] [-p <file_password>]
  fetch <url> [-o <output_file>] [-p <file_password>] [-f]
  list <encrypted_file> [-p <file_password>]
  check <encrypted_file> [-p <file_password>]
  extract <encrypted_file> <output_directory> [-p <file_password>]
  auto add --schedule "<cron_schedule>" --command "<shell_command>" --name "<job_name>" [--log-output <file>]
  auto list
  auto delete <job_id>
  help
  exit

The auto command stores jobs in root's crontab. Command safety is the caller's responsibility.
"""


def load_config() -> dict | None:
    if not CONFIG_FILE.exists():
        return None
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def save_config(value: dict) -> None:
    CONFIG_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    os.chmod(CONFIG_FILE, 0o600)


def shadow_hash(username: str) -> str:
    for line in Path("/etc/shadow").read_text(encoding="utf-8").splitlines():
        fields = line.split(":")
        if fields[0] == username:
            return fields[1]
    return ""


def verify_system_password(username: str) -> bool:
    password = getpass.getpass(f"Enter system password for user '{username}' to confirm: ")
    stored = shadow_hash(username)
    if not stored.startswith("$6$"):
        return False
    parts = stored.split("$")
    salt = parts[2]
    result = subprocess.run(
        ["openssl", "passwd", "-6", "-salt", salt, "-stdin"],
        input=password + "\n", text=True, capture_output=True, check=False,
    )
    return result.returncode == 0 and result.stdout.strip() == stored


def require_confirmation() -> None:
    username = os.environ.get("SUDO_USER")
    if not username or username == "root" or not verify_system_password(username):
        raise RuntimeError("System password verification failed.")


def first_run_setup() -> None:
    print("First time setup: Set your Charcol application password.")
    choice = input("Enter '1' to set a new password, or press Enter to use 'no password' mode: ").strip()
    if choice == "1":
        first = getpass.getpass("New Charcol application password: ")
        second = getpass.getpass("Confirm application password: ")
        if not first or first != second:
            raise RuntimeError("Passwords did not match.")
        save_config({"mode": "password", "password_sha256": hashlib.sha256(first.encode()).hexdigest()})
        print("Charcol application password saved. Please restart the application for changes to take effect.")
    else:
        answer = input("Are you sure you want to use 'no password' mode? (yes/no): ").strip().lower()
        while not answer:
            answer = input("Please answer yes or no: ").strip().lower()
        if answer != "yes":
            raise RuntimeError("Setup cancelled.")
        save_config({"mode": "none"})
        print("Using 'no password' mode. This choice has been remembered.")
        print("Please restart the application for changes to take effect.")


def read_crontab() -> str:
    result = subprocess.run(["crontab", "-l"], text=True, capture_output=True, check=False)
    return result.stdout if result.returncode == 0 else ""


def write_crontab(content: str) -> None:
    subprocess.run(["crontab", "-"], input=content, text=True, check=True)


def load_jobs() -> list:
    if not JOBS_FILE.exists():
        return []
    return json.loads(JOBS_FILE.read_text(encoding="utf-8"))


def save_jobs(jobs: list) -> None:
    CONFIG_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    JOBS_FILE.write_text(json.dumps(jobs, indent=2) + "\n", encoding="utf-8")
    os.chmod(JOBS_FILE, 0o600)


def add_auto(tokens: list[str], config: dict) -> None:
    parser = __import__("argparse").ArgumentParser(prog="auto add")
    parser.add_argument("-s", "--schedule", required=True)
    parser.add_argument("-c", "--command", required=True)
    parser.add_argument("-n", "--name", required=True)
    parser.add_argument("-l", "--log-output", default="/var/log/charcol-auto.log")
    args = parser.parse_args(tokens)
    if not re.fullmatch(r"[0-9*/,-]+\s+[0-9*/,-]+\s+[0-9*/,-]+\s+[0-9*/,-]+\s+[0-9*/,-]+", args.schedule):
        raise RuntimeError("Invalid cron schedule.")
    if config.get("mode") == "none":
        require_confirmation()
    else:
        supplied = input("Charcol application password: ")
        if hashlib.sha256(supplied.encode()).hexdigest() != config.get("password_sha256"):
            raise RuntimeError("Incorrect Charcol application password.")

    job_id = str(uuid.uuid4())
    jobs = load_jobs()
    jobs.append({"id": job_id, "name": args.name, "schedule": args.schedule, "command": args.command})
    current = read_crontab()
    marker = f"# CHARCOL:{job_id}"
    line = f"{args.schedule} CHARCOL_NON_INTERACTIVE=true {args.command} >> {args.log_output} 2>&1"
    write_crontab(current.rstrip() + ("\n" if current.strip() else "") + marker + "\n" + line + "\n")
    save_jobs(jobs)
    print(f"Auto job '{args.name}' (ID: {job_id}) added successfully. The job will run according to schedule.")


def list_auto() -> None:
    jobs = load_jobs()
    if not jobs:
        print("No Charcol-managed auto jobs found.")
        return
    for job in jobs:
        print(f"{job['id']}  {job['schedule']}  {job['name']}  {job['command']}")


def delete_auto(job_id: str) -> None:
    jobs = load_jobs()
    remaining = [job for job in jobs if job["id"] != job_id]
    if len(remaining) == len(jobs):
        print("Job not found.")
        return
    lines = read_crontab().splitlines()
    output = []
    skip = False
    for line in lines:
        if line == f"# CHARCOL:{job_id}":
            skip = True
            continue
        if skip:
            skip = False
            continue
        output.append(line)
    write_crontab("\n".join(output) + ("\n" if output else ""))
    save_jobs(remaining)
    print("Auto job deleted.")


def backup_command(tokens: list[str]) -> None:
    parser = __import__("argparse").ArgumentParser(prog="backup")
    parser.add_argument("-i", "--input", nargs="+", required=True)
    parser.add_argument("-o", "--output")
    parser.add_argument("-p", "--password")
    args = parser.parse_args(tokens)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    output = Path(args.output) if args.output else BACKUP_DIR / (Path(args.input[0]).name + ".zip")
    if not output.is_absolute():
        output = BACKUP_DIR / output
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in args.input:
            source = Path(item)
            if source.is_file():
                archive.write(source, source.name)
            elif source.is_dir():
                for child in source.rglob("*"):
                    if child.is_file():
                        archive.write(child, str(child.relative_to(source.parent)))
    if args.password:
        encrypted = Path(str(output) + ".aes")
        pyAesCrypt.encryptFile(str(output), str(encrypted), args.password, 64 * 1024)
        output.unlink()
        output = encrypted
    os.chmod(output, 0o664)
    print(f"Backup saved to: {output}")


def fetch_command(tokens: list[str]) -> None:
    parser = __import__("argparse").ArgumentParser(prog="fetch")
    parser.add_argument("url")
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-p", "--password")
    parser.add_argument("-f", "--force", action="store_true")
    args = parser.parse_args(tokens)
    parsed = urllib.parse.urlparse(args.url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
        raise RuntimeError("Only external HTTP(S) URLs are supported.")
    destination = Path(args.output)
    if destination.exists() and not args.force:
        raise RuntimeError("Output already exists; use -f to overwrite.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    urllib.request.urlretrieve(args.url, temporary)
    if args.password:
        encrypted = Path(str(destination) + ".aes")
        pyAesCrypt.encryptFile(str(temporary), str(encrypted), args.password, 64 * 1024)
        temporary.unlink()
        destination = encrypted
    else:
        temporary.replace(destination)
    os.chmod(destination, 0o664)
    print(f"Fetched file saved to: {destination}")


def decrypt_archive(source: str, password: str) -> Path:
    temporary = Path("/tmp") / (Path(source).name.removesuffix(".aes"))
    pyAesCrypt.decryptFile(source, str(temporary), password, 64 * 1024)
    return temporary


def shell() -> None:
    config = load_config()
    if config is None:
        first_run_setup()
        return
    print("Charcol The Backup Suit - Development edition 1.0.0")
    print("Entering Charcol interactive shell. Type 'help' for commands, 'exit' to quit.")
    while True:
        try:
            raw = input("charcol> ")
        except EOFError:
            print()
            return
        try:
            tokens = shlex.split(raw)
            if not tokens:
                continue
            command, *arguments = tokens
            if command in {"exit", "quit"}:
                print("Exiting Charcol shell.")
                return
            if command == "help":
                print(HELP_TEXT)
            elif command == "auto":
                if not arguments:
                    raise RuntimeError("Usage: auto add|list|delete ...")
                action, *rest = arguments
                if action == "add":
                    add_auto(rest, config)
                elif action == "list":
                    list_auto()
                elif action == "delete" and rest:
                    delete_auto(rest[0])
                else:
                    raise RuntimeError("Usage: auto add|list|delete ...")
            elif command == "backup":
                backup_command(arguments)
            elif command == "fetch":
                fetch_command(arguments)
            elif command in {"list", "check", "extract"}:
                parser = __import__("argparse").ArgumentParser(prog=command)
                parser.add_argument("archive")
                if command == "extract":
                    parser.add_argument("output")
                parser.add_argument("-p", "--password", required=True)
                args = parser.parse_args(arguments)
                decrypted = decrypt_archive(args.archive, args.password)
                if command == "extract":
                    with zipfile.ZipFile(decrypted) as archive:
                        archive.extractall(args.output)
                    print(f"Archive extracted to: {args.output}")
                elif command == "list":
                    with zipfile.ZipFile(decrypted) as archive:
                        for name in archive.namelist():
                            print(name)
                else:
                    with zipfile.ZipFile(decrypted) as archive:
                        archive.testzip()
                    print("Archive integrity check passed.")
                decrypted.unlink(missing_ok=True)
            else:
                print(f"Command '{command}' is not a recognized Charcol command. Blocked.")
        except SystemExit:
            continue
        except Exception as error:
            print("[ERROR] " + str(error))


def main() -> None:
    arguments = sys.argv[1:]
    if "-R" in arguments or "--reset-password-to-default" in arguments:
        username = os.environ.get("SUDO_USER", "")
        print("Attempting to reset Charcol application password to default.")
        require_confirmation()
        CONFIG_FILE.unlink(missing_ok=True)
        print("Removed existing config file: /root/.charcol/.charcol_config")
        print("Charcol application password has been reset to default (no password mode).")
        print("Please restart the application for changes to take effect.")
        return
    if not arguments or arguments[0] == "shell":
        shell()
        return
    if arguments[0] == "help":
        print(HELP_TEXT)
        return
    print("usage: charcol [--quiet] [-R] {shell,help}")


if __name__ == "__main__":
    main()
