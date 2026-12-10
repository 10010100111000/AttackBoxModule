#!/usr/bin/env python3
import paramiko
import requests

BASE = "http://127.0.0.1:18080"
PASSWORD = "PreviseTrainingUser2026!"


def main():
    session = requests.Session()
    response = session.post(
        BASE + "/login.php",
        data={"username": "ttpwebtest", "password": "webtest123"},
        allow_redirects=False,
        timeout=10,
    )
    assert response.status_code == 302
    files = session.get(BASE + "/files.php", timeout=10)
    assert files.status_code == 200 and "siteBackup.zip" in files.text
    assert session.get(BASE + "/rce-proof.txt", timeout=10).status_code == 200

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect("127.0.0.1", port=12222, username="m4lwhere", password=PASSWORD, timeout=10)
    _, stdout, stderr = ssh.exec_command("cat /home/m4lwhere/user.txt && stat -c '%a %u %g' /bin/bash", timeout=10)
    result = stdout.read().decode().splitlines()
    error = stderr.read().decode()
    assert result[0].startswith("TTP{"), error
    assert result[1] == "4755 0 0", result
    ssh.close()
    print("Previse application state, SSH access and privilege-boundary state survived container restart.")


if __name__ == "__main__":
    main()
