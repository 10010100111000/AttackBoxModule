#!/usr/bin/env python3
"""Create a KDBX3 database with kpcli, then seed its real entries with PyKeePass."""
import os
import pwd
import pty
import select
import time
from pathlib import Path

from pykeepass import PyKeePass

DATABASE = Path("/home/matthew/personal.kdbx")


def required(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit("Missing required runtime setting: " + name)
    return value


def read_until(fd: int, marker: bytes, timeout: int = 30) -> bytes:
    output = bytearray()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        ready, _, _ = select.select([fd], [], [], 0.5)
        if not ready:
            continue
        try:
            chunk = os.read(fd, 4096)
        except OSError:
            break
        if not chunk:
            break
        output.extend(chunk)
        if marker.lower() in bytes(output).lower():
            return bytes(output)
    raise RuntimeError(
        "kpcli did not display expected initialization prompt "
        + repr(marker)
        + "; output="
        + bytes(output[-2000:]).decode("utf-8", errors="replace")
    )


def write_line(fd: int, value: str) -> None:
    os.write(fd, value.encode("utf-8") + b"\n")


def create_kdbx3(master_password: str) -> None:
    pid, terminal = pty.fork()
    if pid == 0:
        os.execvp("kpcli", ["kpcli"])
        os._exit(127)

    transcript = bytearray()
    status = None

    def expect(marker: bytes) -> None:
        transcript.extend(read_until(terminal, marker))

    try:
        expect(b"kpcli:/>")
        # kpcli 3.8.1 starts with an empty KDBX3-compatible database.
        # The "newdb" command was only introduced in kpcli 4.0.
        write_line(terminal, "saveas " + str(DATABASE))
        expect(b"provide the master password")
        write_line(terminal, master_password)
        expect(b"retype")
        write_line(terminal, master_password)
        expect(b"kpcli:/>")
        write_line(terminal, "exit")
        _, status = os.waitpid(pid, 0)
        pid = None
    finally:
        if pid is not None:
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
            try:
                os.waitpid(pid, 0)
            except ChildProcessError:
                pass
        try:
            os.close(terminal)
        except OSError:
            pass

    if status != 0:
        raise RuntimeError(
            "kpcli database creation exited with status "
            + str(status)
            + "; transcript="
            + bytes(transcript[-5000:]).decode("utf-8", errors="replace")
        )


def main() -> None:
    master = required("MAILROOM_KEEPASS_MASTER")
    root_password = required("MAILROOM_ROOT_PASSWORD")
    matthew_password = required("MAILROOM_MATTHEW_PASSWORD")
    gitea_password = required("MAILROOM_GITEA_ADMIN_PASSWORD")

    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    if not DATABASE.exists():
        create_kdbx3(master)

    database = PyKeePass(str(DATABASE), password=master)
    if database.version[0] != 3:
        raise SystemExit("Mailroom KeePass database must remain KDBX3 for kpcli 3.8.1 compatibility")

    group = next((item for item in database.root_group.subgroups if item.name == "Root"), None)
    if group is None:
        group = database.add_group(database.root_group, "Root")

    # Preserve the five titles and visible URLs from the original Root
    # group. Public walkthroughs do not disclose credentials for every
    # non-root record, so do not turn a displayed URL into a guessed password.
    expected = {
        "food account": ("", "", "door.dash.local", ""),
        "GItea Admin account": ("administrator", gitea_password, "git.mailroom.ttp", ""),
        "gitea database password": ("", "", "", ""),
        "My Gitea Account": ("matthew", matthew_password, "git.mailroom.ttp", ""),
        "root acc": ("root", root_password, "", "root account for sysadmin jobs"),
    }
    entries = {entry.title: entry for entry in database.entries}
    changed = False
    for title, (username, password, url, notes) in expected.items():
        entry = entries.get(title)
        if entry is None:
            database.add_entry(group, title, username, password, url=url, notes=notes)
            changed = True
        elif (
            entry.username != username
            or entry.password != password
            or entry.url != url
            or entry.notes != notes
        ):
            entry.username = username
            entry.password = password
            entry.url = url
            entry.notes = notes
            changed = True

    actual_root_titles = [entry.title for entry in group.entries]
    expected_root_titles = list(expected)
    if actual_root_titles != expected_root_titles:
        raise SystemExit(
            "KeePass Root entries differ from the original five-entry order: "
            + repr(actual_root_titles)
        )

    if changed:
        database.save()

    matthew = pwd.getpwnam("matthew")
    os.chown(DATABASE, matthew.pw_uid, matthew.pw_gid)
    os.chmod(DATABASE, 0o600)
    print("Mailroom KDBX3 KeePass database ready")


if __name__ == "__main__":
    main()
