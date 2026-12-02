# Conversor — Writeup

## 1. Reconnaissance

The target exposes HTTP and SSH. The web service uses the `conversor.htb` virtual host. Add the target address to the AttackBox hosts file, visit the site, register an account and sign in. The dashboard accepts an Nmap XML document and an XSLT stylesheet. Confirm normal conversion before investigating the source.

## 2. Source discovery

The About page provides `source_code.tar.gz`. Review `app.py`, `install.md` and the directory layout.

The conversion route saves both uploads before parsing them. Destination paths are built from the upload directory and client-provided filenames. Python's `os.path.join` discards the preceding directory when a later component is absolute; the application does not constrain the resolved destination.

The XML parser disables external entity resolution and network access. This is not an XXE route. The XSLT stylesheet is parsed separately and executed by libxslt. EXSLT `document` can write transformation output to a filesystem path.

## 3. Discover the execution boundary

The deployment notes describe a cron entry that executes every Python file in `/var/www/conversor.htb/scripts/` as `www-data`. Use either the absolute-filename upload behavior or the EXSLT file-write behavior to place a Python script in that directory. The cron job executes it on its next run.

The Web Flag is readable by the resulting `www-data` process. The two file-write primitives are independent; one is sufficient for the foothold.

## 4. Recover the SSH credential

The source identifies the SQLite database at `/var/www/conversor.htb/instance/users.db`. The application stores unsalted MD5 password hashes. Recover the lab account's password from the database and verify the same credential over SSH as `labuser`. The username/password are intentionally authored for this reconstruction rather than copied from the original HTB machine.

Retrieve the User Flag from `/home/labuser/user.txt`.

## 5. Current completion boundary

The current Docker Lab ends with SSH access as `labuser` and the User Flag. The original machine's Root stage is intentionally deferred; see `ROOT_DEFERRED.md`. Do not claim a successful needrestart privilege escalation for this release.

## 6. Flag boundaries

| Stage | Identity | Flag |
|---|---|---|
| Web foothold | www-data | Web Flag |
| SSH pivot | labuser | User Flag |

## 7. Remediation

- Generate upload filenames server-side and verify the resolved path remains under the intended storage directory.
- Disable dangerous XSLT file/network access and EXSLT write extensions for untrusted stylesheets.
- Never execute arbitrary scripts from a web-writable directory through cron.
- Replace unsalted MD5 with a modern password hashing scheme and unique salts.
- Do not reuse application passwords for SSH.
- Remove the unrestricted sudo allowance for needrestart and keep the package patched.

## References

- [0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [Ubuntu — CVE-2024-48990](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart v3.7](https://github.com/liske/needrestart/tree/v3.7)
