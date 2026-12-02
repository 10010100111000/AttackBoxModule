# HTB Conversor — standalone reconstruction

**Source:** Hack The Box Conversor (Linux, Easy). This Lab is an independent reconstruction of that one machine. It does not combine components or attack paths from other machines.

## Included target

- Ubuntu 22.04
- Apache + mod_wsgi
- Python 3 / Flask
- lxml + libxml2/libxslt (EXSLT enabled)
- SQLite
- OpenSSH
- Cron
- Upstream needrestart **v3.7** with the original vulnerable interpreter scan behavior

The original application source archive is exposed by the About page. This project independently recreates its observable Flask routes, SQLite schema, XML/XSLT conversion, upload handling, session model and installation notes. It is not a byte-for-byte copy of private upstream source.

## Intended path

1. Register and sign in to the normal web application.
2. Inspect the About page and download the source archive.
3. Review the XML/XSLT conversion flow and discover both genuine file-write routes:
   - absolute filename / path handling in `os.path.join`;
   - libxslt EXSLT `document` output.
4. Identify the cron entry in the deployment notes. It runs Python scripts in the application scripts directory as `www-data`.
5. Use the resulting Web foothold to inspect the SQLite `users` table, recover the MD5 hash and identify the reused SSH credential.
6. SSH as `labuser` and inspect the permitted sudo command.
7. Exploit upstream needrestart v3.7 / CVE-2024-48990 through a running Python process with attacker-controlled `PYTHONPATH` and a native `importlib/__init__.so` extension to reach root.

## Intentional reconstruction choices

The SSH account and password are lab-authored values, not claims about the original HTB account. The original machine's User and Root stages remain the same type of boundary: SSH user access followed by local root escalation. TryToPwn adds a Web-stage Flag at the `www-data` boundary.

## Build and run

```sh
docker build -t ttp-conversor:local -f labs/conversor/Dockerfile .
docker run --rm -d --name conversor \
  --memory 700m --cpus 1 --pids-limit 180 \
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
  ttp-conversor:local
docker inspect -f '{{.State.Health.Status}}' conversor
```

Browse to `http://127.0.0.1:8080`. The original virtual host name is `conversor.htb`; add it to the AttackBox hosts file when following the Challenge.

## Verification

The dedicated workflow builds one fresh target and uses an independent attacker on a private Docker network. It verifies ordinary registration/login/conversion, the real upload-path and EXSLT file-write routes, cron execution as `www-data`, the exact Web Flag, SQLite hash recovery, SSH access, the real needrestart 3.7 version, CVE-2024-48990 execution and exact User/Root Flags. The attacker has no target filesystem mount or Docker socket.

## Sources

- [HTB Conversor](https://www.hackthebox.com/machines/conversor)
- [0xdf full writeup](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [CVE-2024-48990 — Ubuntu security tracker](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart upstream v3.7](https://github.com/liske/needrestart/tree/v3.7)
