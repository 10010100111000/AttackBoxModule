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

## 5. Root via needrestart 3.7 / CVE-2024-48990

The `labuser` account is allowed to run `/usr/sbin/needrestart` as root without a password. The target deliberately builds upstream needrestart v3.7 because Ubuntu Jammy's packaged security version includes the CVE fix.

The vulnerable Python interpreter scan starts a new Python process while inspecting a running Python process. It carries the inspected process's `PYTHONPATH` into that privileged interpreter. A user-controlled startup module can therefore execute in the root context.

The stock needrestart configuration blacklists interpreter sources under `/tmp`, `/var` and `/run`. The player-side E2E stages a long-running Python process and a `sitecustomize.py` startup module under `/dev/shm`, then invokes the sudo-authorized needrestart command. The dedicated E2E confirms that the vulnerable process scan sees the sibling Python process and that the privileged interpreter startup hook executes as root.

The Docker target needs `CAP_SYS_PTRACE` so needrestart can inspect sibling processes inside its own PID namespace. The target remains in a private PID namespace. CI does not use `--privileged`, host PID sharing, `SYS_ADMIN`, Docker Socket, `docker exec` or target filesystem mounts to complete the attack.

After the privileged execution boundary is reached, retrieve the Root Flag from `/root/root.txt`.

## 6. Flag boundaries

| Stage | Identity | Flag |
|---|---|---|
| Web foothold | www-data | Web Flag |
| SSH pivot | labuser | User Flag |
| Local privilege escalation | root | Root Flag |

## 7. Remediation

- Generate upload filenames server-side and verify the resolved path remains under the intended storage directory.
- Disable dangerous XSLT file/network access and EXSLT write extensions for untrusted stylesheets.
- Never execute arbitrary scripts from a web-writable directory through cron.
- Replace unsalted MD5 with a modern password hashing scheme and unique salts.
- Do not reuse application passwords for SSH.
- Remove the unrestricted sudo allowance for needrestart and keep the package patched.
- Do not launch privileged interpreter processes with environment variables inherited from untrusted users; sanitize `PYTHONPATH` and related variables before process inspection.

## References

- [0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)
- [Ubuntu — CVE-2024-48990](https://ubuntu.com/security/CVE-2024-48990)
- [needrestart v3.7](https://github.com/liske/needrestart/tree/v3.7)
