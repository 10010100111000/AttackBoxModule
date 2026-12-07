from __future__ import annotations

import os
import pathlib
import subprocess
import tempfile
import time

HOST = os.environ.get("TARGET_HOST", "titanic-target")
PASSWORD_FILE = pathlib.Path(os.environ.get("DEVELOPER_PASSWORD_FILE", "/state/developer-password"))
PASSWORD = PASSWORD_FILE.read_text(encoding="utf-8").strip()
SSH = [
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "LogLevel=ERROR",
    "-o", "ConnectTimeout=5",
    "-o", "PreferredAuthentications=password",
    "-o", "PubkeyAuthentication=no",
]

def run(args, timeout=20):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(f"command failed ({result.returncode}): {args!r}\\n{result.stderr}")
    return result

def main():
    assert PASSWORD_FILE.is_file(), "User-stage password recovery artifact is missing"
    who = run(["sshpass", "-p", PASSWORD, "ssh", *SSH, f"developer@{HOST}", "id -u"])
    assert who.stdout.strip() == "1000", "Root-stage test must start as the ordinary developer account"

    source = r"""
#include <stdio.h>
#include <unistd.h>
#include <sys/types.h>

__attribute__((constructor)) static void record_effective_uid(void) {
    FILE *fp = fopen("/home/developer/appimage-root-proof", "w");
    if (fp != NULL) {
        fprintf(fp, "%d\n", (int)geteuid());
        fclose(fp);
    }
}
"""
    with tempfile.TemporaryDirectory(prefix="titanic-root-smoke-") as tmp:
        c_file = pathlib.Path(tmp) / "probe.c"
        so_file = pathlib.Path(tmp) / "libxcb.so.1"
        c_file.write_text(source, encoding="utf-8")
        run(["gcc", "-shared", "-fPIC", "-O2", "-o", str(so_file), str(c_file)])
        run([
            "sshpass", "-p", PASSWORD, "scp", *SSH,
            str(so_file),
            f"developer@{HOST}:/opt/app/static/assets/images/libxcb.so.1",
        ])

    deadline = time.monotonic() + 100
    while time.monotonic() < deadline:
        check = subprocess.run([
            "sshpass", "-p", PASSWORD, "ssh", *SSH,
            f"developer@{HOST}",
            "test -s /home/developer/appimage-root-proof && cat /home/developer/appimage-root-proof && stat -c '%u:%g:%a' /home/developer/appimage-root-proof",
        ], capture_output=True, text=True, timeout=10)
        if check.returncode == 0 and check.stdout.strip():
            proof = check.stdout.splitlines()
            assert proof[0].strip() == "0", (
                "The AppImage current-directory shared library did not run with effective UID 0"
            )
            assert proof[1].strip() == "0:0:644", (
                "The proof file was not created by root with the expected ownership and mode"
            )
            run([
                "sshpass", "-p", PASSWORD, "ssh", *SSH,
                f"developer@{HOST}",
                "rm -f /opt/app/static/assets/images/libxcb.so.1 /home/developer/appimage-root-proof",
            ])
            print("PASS: independent developer account uploaded a shared library to the writable image directory")
            print("PASS: the actual root cron/AppImage invocation loaded the current-directory library")
            print("PASS: the library constructor observed effective UID 0 and created a root-owned proof file")
            return
        time.sleep(2)

    raise AssertionError("No root-owned AppImage library-load proof appeared within 100 seconds")

if __name__ == "__main__":
    main()
