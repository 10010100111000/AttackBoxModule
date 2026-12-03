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
- Upstream needrestart **v3.7** retained to reproduce the original CVE-2024-48990 Root stage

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
7. For the Root exercise, start a long-running Python process with a controlled `PYTHONPATH` under `/dev/shm`, then invoke the permitted `needrestart` command. The target runtime requires `CAP_SYS_PTRACE` within its isolated PID namespace so the real v3.7 process scanner can inspect sibling processes. No host PID namespace, privileged mode, `SYS_ADMIN`, or Docker Socket is used.

## Intentional reconstruction choices

The SSH account and password are lab-authored values, not claims about the original HTB account. The current release has three active learning checkpoints: Web (`www-data`), User (`labuser` over SSH), and Root (`needrestart` CVE-2024-48990).

## Build and run

```sh
docker build -t ttp-conversor:local -f labs/conversor/Dockerfile labs/conversor
docker run --rm -d --name conversor \
  --memory 700m --cpus 1 --pids-limit 180 --cap-add SYS_PTRACE \
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
  ttp-conversor:local
docker inspect -f '{{.State.Health.Status}}' conversor
```

Browse to `http://127.0.0.1:8080`. The original virtual host name is `conversor.htb`; add it to the AttackBox hosts file when following the Challenge.

## Ordinary report management and example workflow

The dashboard already performed genuine XML/XSLT conversions, but it described an example XSLT stylesheet on the About page without linking to the bundled `static/nmap.xslt`. A new user therefore had no working example to try from the documented UI. The fixed About and Dashboard pages now link directly to that **existing real stylesheet** and to a small example Nmap XML scan. Uploading both executes the unchanged native lxml/libxslt conversion and creates an actual report.

Previously the hourly cleanup deleted old generated HTML but left SQLite `files` records indefinitely, producing dead report links. The same cleanup job now reconciles its database records, and the Dashboard filters any missing report rows immediately. Each stored report also has a working owner-scoped HTML download and explicit delete operation (CSRF token plus user-bound SQLite lookup), without inventing a separate service or API. The UI states the existing one-hour retention policy. These are normal product workflows, not new vulnerability shortcuts.

**Unchanged intentional behavior:** the registered user's XSLT upload is still parsed by native lxml/libxslt; `os.path.join` still receives the original uploaded filenames; EXSLT document output and the real cron script execution boundary remain exactly as before. The SSH account remains a Lab-authored credential; the vulnerable needrestart version and its sudo boundary are retained to reproduce the original Root stage. The expanded CI uses real form uploads and checks the sample conversion, report view/download/delete, cross-account access isolation and expired-file cleanup in the actual container.

## Verification

The CI workflow checks that the real target image builds, starts and reports healthy; Apache, SSH and cron are running; the public routes and source archive work; normal registration/login/XML-XSLT conversion succeeds; and all three Web/User/Root Flags match the versioned release manifest and their Challenge answers. Release `0.2.0` publishes the Root Flag and its Challenge answer; release `0.1.0` remains unchanged.

The original Web/User smoke passed in CI #46934192882. The final 0.2.0 release and full Root chain passed in [CI #47193629612](https://github.com/10010100111000/AttackBoxModule/actions/runs/47193629612).

This Lab has two complementary CI gates: the normal application smoke and the dedicated independent player-side Web-to-Root E2E. The latter passed in [CI #47193629612](https://github.com/10010100111000/AttackBoxModule/actions/runs/47193629612): absolute upload path / EXSLT write, cron Web foothold, SQLite MD5 recovery, SSH User, and needrestart 3.7 CVE-2024-48990 Root execution. The test uses one target container and one isolated attacker container on an internal network. The target is granted only `CAP_SYS_PTRACE` within its private PID namespace; it is not privileged and shares neither the host PID namespace nor Docker Socket.

Release `0.2.0` activates the Root Challenge while retaining the existing Web and User Flag values. The previous `0.1.0` manifest remains immutable for historical releases. Final target image: **269,313,567 bytes**; runtime sample: **59.1 MiB / 68 PIDs** under the 700 MiB / 180 PID test limit.

## Sources

- [HTB Conversor](https://www.hackthebox.com/machines/conversor)
- [0xdf full writeup](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [CVE-2024-48990 — Ubuntu security tracker](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart upstream v3.7](https://github.com/liske/needrestart/tree/v3.7)
