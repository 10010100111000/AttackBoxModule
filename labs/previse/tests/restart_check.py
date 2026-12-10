#!/usr/bin/env python3
import json
import re
from pathlib import Path

import paramiko
import requests

LAB = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:18080"
PASSWORD = "PreviseTrainingUser2026!"
MANIFEST = json.loads((LAB / "flags/releases/0.1.0.json").read_text())
USER_FLAG = MANIFEST["flags"]["user"]
ROOT_FLAG = MANIFEST["flags"]["root"]


def main():
    session = requests.Session()
    response = session.post(
        BASE + "/login.php",
        data={"username": "ttpwebtest", "password": "webtest123"},
        allow_redirects=False,
        timeout=10,
    )
    assert response.status_code == 302
    assert session.cookies.get("PHPSESSID")

    files = session.get(BASE + "/files.php", timeout=10)
    assert files.status_code == 200 and "siteBackup.zip" in files.text
    match = re.search(r'href="download.php\?file=(\d+)">proof\.php</a>', files.text)
    assert match, "uploaded file did not survive container restart"
    uploaded = session.get(BASE + "/download.php", params={"file": match.group(1)}, timeout=10)
    assert uploaded.status_code == 200
    assert uploaded.content == b"<?php echo 'UPLOAD_EXECUTED'; ?>"

    log_export = session.post(BASE + "/logs.php", data={"delim": "comma"}, timeout=15)
    assert log_export.status_code == 200 and b"ttpwebtest" in log_export.content

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(
        "127.0.0.1",
        port=12222,
        username="m4lwhere",
        password=PASSWORD,
        timeout=10,
    )
    _, stdout, stderr = ssh.exec_command(
        "cat /home/m4lwhere/user.txt && stat -c '%a %u %g' /bin/bash",
        timeout=10,
    )
    result = stdout.read().decode().splitlines()
    error = stderr.read().decode()
    assert result[0] == USER_FLAG, error
    assert result[1] == "4755 0 0", result

    _, stdout, stderr = ssh.exec_command("/bin/bash -p -c 'cat /root/root.txt'", timeout=10)
    assert stdout.read().decode().strip() == ROOT_FLAG, stderr.read().decode()
    ssh.close()
    print("Previse account, uploaded file, access log, SSH and Root Flag survived container restart.")


if __name__ == "__main__":
    main()
