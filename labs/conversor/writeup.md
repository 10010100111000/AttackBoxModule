# Conversor — Writeup

## Scope and disclosed deviations

This is an independent reconstruction of one HTB machine. The TryToPwn version uses a new SSH account and password, and adds a Web Flag at the existing www-data boundary. It retains the source machine's web file-write, cron, SQLite, SSH, sudo and needrestart stages.

## 1. Reconnaissance

Enumerate TCP services and inspect the HTTP response. The web application is hosted as `conversor.htb`; map that hostname to the target address. Register an account and sign in. The dashboard accepts Nmap XML and an XSLT stylesheet. Upload the provided sample files first to understand the normal conversion behavior.

## 2. Source discovery

The About page provides `source_code.tar.gz`. Inspect `app.py` and `install.md`.

The conversion handler saves both uploaded files before parsing them. It constructs each destination with `os.path.join(UPLOAD_FOLDER, client_filename)` without constraining the resolved path. A client-supplied absolute path therefore replaces the upload directory.

The XML parser disables external entities and network access. This is not an XXE challenge. The XSLT stylesheet is parsed separately and executed by libxslt. The default XSLT processor supports EXSLT `document`, which can write transformation output to a local path.

The installation notes describe a cron loop that executes Python scripts from the application's scripts directory as `www-data`.

## 3. Obtain the Web foothold

Use one of the two genuine file-write paths to place a Python callback script in the cron-executed scripts directory. The cron loop runs it on its next scheduled invocation. Confirm the execution identity is `www-data` and retrieve the Web Flag readable by that account.

The upload-path override and the EXSLT write are independent alternatives. They are not chained together artificially.

## 4. Recover SSH access

Read the SQLite database identified in the source. The application stores unsalted MD5 password hashes. Recover the seeded `labuser` password offline, then test the same credential against SSH. The TryToPwn password is intentionally different from the original HTB machine.

After logging in, retrieve the User Flag from the account's home directory.

## 5. Root via needrestart

Inspect sudo permissions and identify the permitted `/usr/sbin/needrestart` command. Confirm that the installed program is the upstream vulnerable v3.7 build.

CVE-2024-48990 allows a local user to influence the Python module search path used when needrestart scans Python processes. Start a long-running Python process with a controlled `PYTHONPATH` and a malicious `importlib` module. Then invoke the allowed needrestart command. When the privileged scan imports the attacker-controlled module, it executes with effective UID 0.

Use the resulting root proof to retrieve `/root/root.txt`. The acceptance test must demonstrate the actual needrestart behavior; a helper script or pre-created SUID binary is not an acceptable substitute.

## Flag boundaries

| Stage | Identity | Flag |
|---|---|---|
| Web foothold | www-data | Web Flag (TryToPwn checkpoint) |
| SSH foothold | labuser | User Flag |
| Local privilege escalation | root | Root Flag |

## Remediation

- Generate server-side upload filenames and enforce resolved-path containment.
- Restrict XSLT file/network access and disable dangerous EXSLT write extensions.
- Never execute every Python file in a web-writable directory from cron.
- Replace unsalted MD5 with a modern password hash.
- Do not reuse application passwords for SSH.
- Remove unnecessary sudo permissions for needrestart and apply vendor security updates.

## References

- [0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [Ubuntu — CVE-2024-48990](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart v3.7](https://github.com/liske/needrestart/tree/v3.7)
