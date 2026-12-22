#!/usr/bin/env python3
"""Verify SSH as jnelson and su root via actual terminal prompts."""
import os
import sys
import pexpect

host = os.environ.get("METATWO_TEST_HOST", "127.0.0.1")
port = os.environ.get("METATWO_SSH_PORT", "10022")
ssh_password = os.environ["METATWO_SSH_RECOVERED_PASSWORD"]
root_password = os.environ["METATWO_ROOT_PASSWORD"]
child = pexpect.spawn("ssh", ["-tt", "-p", port, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "PreferredAuthentications=password", "-o", "PubkeyAuthentication=no", "-o", "ConnectTimeout=10", f"jnelson@{host}", "su -c 'id -u; cat /root/root.txt; echo METATWO_ROOT_OK'"], encoding="utf-8", timeout=20, echo=False)
try:
    if child.expect([r"(?i)password:", pexpect.EOF, pexpect.TIMEOUT]) != 0:
        raise RuntimeError("SSH authentication prompt missing")
    child.sendline(ssh_password)
    if child.expect([r"(?i)password:", r"(?i)permission denied|authentication failure", pexpect.EOF, pexpect.TIMEOUT]) != 0:
        raise RuntimeError("su authentication prompt missing")
    child.sendline(root_password)
    if child.expect([r"(?m)^0\r?$", r"(?i)authentication failure|su: failure", pexpect.EOF, pexpect.TIMEOUT]) != 0:
        raise RuntimeError("su failed to obtain uid 0")
    if child.expect([r"(?m)^TTP[{][a-z2-7]{16}[}]\r?$", pexpect.EOF, pexpect.TIMEOUT]) != 0:
        raise RuntimeError("root flag missing or invalid after su")
    if child.expect(["METATWO_ROOT_OK", pexpect.EOF, pexpect.TIMEOUT]) != 0:
        raise RuntimeError("root command marker missing")
    print("ROOT SU PASSED: jnelson SSH -> su -> uid 0")
except (RuntimeError, pexpect.ExceptionPexpect) as exc:
    print(f"ROOT SU FAILED: {exc}", file=sys.stderr)
    sys.exit(1)
finally:
    child.close(force=True)
