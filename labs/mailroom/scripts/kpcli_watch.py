#!/usr/bin/env python3
"""Run the real kpcli client as Matthew and feed it the KeePass master prompt."""
import os
import pty
import pwd
import select
import signal
import time

MASTER_FILE = "/root/.mailroom-kpcli-master"
DATABASE = "/home/matthew/personal.kdbx"
SESSION_SECONDS = 90


def read_until(fd: int, marker: bytes, timeout: int) -> bytes:
    output = bytearray()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        ready, _, _ = select.select([fd], [], [], 0.5)
        if not ready:
            continue
        try:
            chunk = os.read(fd, 4096)
        except OSError:
            return bytes(output)
        if not chunk:
            return bytes(output)
        output.extend(chunk)
        if marker.lower() in bytes(output).lower():
            return bytes(output)
    raise TimeoutError("kpcli did not display the expected prompt: " + repr(marker))


def run_session(master_password: str) -> None:
    pid, terminal = pty.fork()
    if pid == 0:
        account = pwd.getpwnam("matthew")
        os.initgroups(account.pw_name, account.pw_gid)
        os.setgid(account.pw_gid)
        os.setuid(account.pw_uid)
        os.environ.update({
            "HOME": account.pw_dir,
            "USER": account.pw_name,
            "LOGNAME": account.pw_name,
            "TERM": "xterm",
            "LD_PRELOAD": "/usr/local/lib/libmailroom-ptrace.so"
        })
        os.execvp("kpcli", ["kpcli"])
        os._exit(127)

    try:
        read_until(terminal, b"kpcli:/>", 30)
        os.write(terminal, ("open " + DATABASE + "\n").encode())
        read_until(terminal, b"provide the master password", 30)
        # Leave a real interactive password read visible to strace.
        time.sleep(8)
        # The original automation types one incorrect character and
        # erases it. The read syscall therefore contains an octal \10
        # backspace which the player must interpret to recover the password.
        typed_password = master_password[:8] + "x\x08" + master_password[8:]
        os.write(terminal, typed_password.encode() + b"\n")
        read_until(terminal, b"kpcli:/>", 30)
        time.sleep(SESSION_SECONDS)
        os.write(terminal, b"exit\n")
    finally:
        try:
            os.close(terminal)
        except OSError:
            pass
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            os.waitpid(pid, 0)
        except ChildProcessError:
            pass


def main() -> None:
    with open(MASTER_FILE, "r", encoding="utf-8") as handle:
        master_password = handle.read().strip()
    if not master_password:
        raise SystemExit("KeePass master password file is empty")

    while True:
        try:
            run_session(master_password)
        except Exception as error:
            print("kpcli session restart: " + str(error), flush=True)
            time.sleep(5)
        time.sleep(8)


if __name__ == "__main__":
    main()
