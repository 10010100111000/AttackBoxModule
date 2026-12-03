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
- Upstream needrestart **v3.7** retained for a deferred, unverified Root exercise (not part of the current Challenges)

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
7. For the Root exercise, start a long-running Python process with a controlled `PYTHONPATH` under `/dev/shm`, then invoke the permitted `needrestart` command. The target runtime requires `CAP_SYS_PTRACE` within its isolated PID namespace so the real v3.7 process scanner can inspect sibling processes. No host PID namespace or privileged container is required.

## Intentional reconstruction choices

The SSH account and password are lab-authored values, not claims about the original HTB account. The current published release has two active learning checkpoints: Web (`www-data`) and User (`labuser` over SSH). Root remains unpublished until the dedicated CVE E2E passes with the documented runtime capability.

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

**Unchanged intentional behavior:** the registered user's XSLT upload is still parsed by native lxml/libxslt; `os.path.join` still receives the original uploaded filenames; EXSLT document output and the real cron script execution boundary remain exactly as before. No modifications are made to the SSH account, needrestart, privilege settings, versioned Flag seeds, or either active Challenge answer. The expanded CI uses real form uploads and checks the sample conversion, report view/download/delete, cross-account access isolation and expired-file cleanup in the actual container.

## Verification

The CI workflow checks that the real target image builds, starts and reports healthy; Apache, SSH and cron are running; the public routes and source archive work; normal registration/login/XML-XSLT conversion succeeds; and the two active Web/User Flags match the versioned release manifest and their Challenge answers. The historical Root seed remains reserved in the current published manifest. Root Challenge publication is gated on the dedicated CVE E2E and a new versioned release.

The startup/application and Flag smoke passed on commit `8f18ca7` ([CI run #46934192882](https://github.com/10010100111000/AttackBoxModule/actions/runs/46934192882)).

This is a **target startup and application smoke check**, not an independent exploitation test. The previous full-chain attacker script is not part of the required CI gate because its historical runs failed and that validation scope is not required for Lab releases. The independent CI has successfully reached the Web and SSH/User stages (for example [run #46941395995](https://github.com/10010100111000/AttackBoxModule/actions/runs/46941395995)), but its overall outcome failed at Root. There is no verified Root completion, so no Root Challenge is shipped.
## Deferred Root stage

`labs/conversor/ROOT_DEFERRED.md` records the postponed Root exercise. Do not grant extra Docker capabilities globally for this Lab, and do not advertise or synchronize a Root Challenge answer until the same deployment constraints have passed validation. Historical 0.1.0 Root seeds are retained solely for compatibility; there is no active Root quiz.

## Sources

- [HTB Conversor](https://www.hackthebox.com/machines/conversor)
- [0xdf full writeup](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [CVE-2024-48990 — Ubuntu security tracker](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart upstream v3.7](https://github.com/liske/needrestart/tree/v3.7)
