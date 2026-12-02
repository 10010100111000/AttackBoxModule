# HTB Conversor — standalone reconstruction

**Source:** Hack The Box Conversor (Linux, Easy). This is a single-source reconstruction; no other machine's services or vulnerabilities are included.

## Target stack

- Ubuntu 22.04
- Apache 2.4 + mod_wsgi
- Python 3 / Flask
- lxml + libxml2/libxslt (EXSLT document enabled)
- SQLite
- OpenSSH and cron
- Upstream needrestart **v3.7**, built from its upstream tag to avoid Ubuntu's patched Jammy package

The original application archive is exposed by the reconstructed About page. The public writeup documents the observable application routes and source archive layout. This project independently rebuilds those behaviors; it is not a byte-for-byte copy of the original VM.

## Intended attack path

1. Discover the HTTP service and map `conversor.htb`.
2. Register and log in to the normal application.
3. Download and inspect `source_code.tar.gz` and the installation notes.
4. Identify the two genuine write primitives: unsafe `os.path.join` upload destinations and libxslt EXSLT `document`.
5. Write a Python script into the cron-executed directory and obtain the `www-data` boundary.
6. Inspect the SQLite database, recover the MD5 password offline, and reuse it for SSH as `labuser`.
7. Enumerate sudo and exploit the real needrestart v3.7 / CVE-2024-48990 process-environment handling to reach root.

The application username and password are TryToPwn-created values rather than the original HTB credentials. The original learning sequence and trust boundaries are retained.

## Build and run

```sh
docker build -t ttp-conversor:local -f labs/conversor/Dockerfile labs/conversor
docker run --rm -d --name conversor \
  --memory 700m --cpus 1 --pids-limit 180 \
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
  ttp-conversor:local
docker inspect -f '{{.State.Health.Status}}' conversor
```

Open `http://127.0.0.1:8080`. For the original virtual-host experience, add `127.0.0.1 conversor.htb` to the AttackBox hosts file and browse to `http://conversor.htb:8080`.

## Verification status

The dedicated GitHub Actions workflow is intended to prove the full path from an independent attacker on an isolated Docker network. It must verify normal registration/conversion, both file-write surfaces, cron execution as www-data, SQLite hash recovery, SSH, the vulnerable needrestart version, and exact versioned Web/User/Root Flags. A successful image build alone is not full-chain acceptance.

## Sources

- [HTB Conversor](https://www.hackthebox.com/machines/conversor)
- [0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [Ubuntu CVE-2024-48990 tracker](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart upstream v3.7](https://github.com/liske/needrestart/tree/v3.7)
