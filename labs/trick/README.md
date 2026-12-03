# Trick — DNS / SQLi FILE / nested traversal / Fail2ban

**Status: four-Flag single-target E2E passed.** One target image is shared by four independently completable Challenges. This is an independent training reconstruction of the retired HTB Trick machine, not the original VM or original private application source. It preserves the observable attack sequence and uses real services and real OS permissions; it does not claim byte-for-byte source fidelity.

## Challenge set

This Lab backs four Challenges: **Payroll Records** (SQL injection and a database Flag), **File Disclosure** (MariaDB FILE/LOAD_FILE and a file Flag), **Marketing Access** (nested PHP traversal, SSH key and User Flag), and **Service Recovery** (Fail2ban privilege escalation and Root Flag). The first three can be completed independently of the Linux privilege-escalation Challenge. All four reuse the same target image.

## Learning objectives

- file_read.nested-traversal: bypass a one-pass ../ removal with a nested traversal path.
- file_read.lfi: make a real PHP include() read files outside the intended web directory.
- sqli.auth-bypass: exploit an unsafe SQL query in the payroll login workflow.
- sqli.file-operations: use MariaDB's real FILE privilege and LOAD_FILE() to infer the contents of an OS-readable Nginx configuration file.
- Linux identity boundaries: distinguish the MariaDB service account from the Marketing PHP-FPM worker running as michael.
- Fail2ban action execution: modify a real Fail2ban action file through a group-writable directory, restart the real service through the narrow sudo rule, and cause the root-run action to disclose the Root Flag.

## Observable attack path

1. Add only the initial `trick.test` name to the AttackBox `/etc/hosts` file using the target IP shown by the platform.
2. Query the target's reverse DNS record and request an AXFR transfer for `trick.test`.
3. Discover `preprod-payroll.trick.test` from the transferred zone, then add that discovered name to `/etc/hosts`.
4. Inspect the normal payroll login request and identify the unsafe SQL query.
5. Use boolean conditions against LOAD_FILE('/etc/nginx/http.d/trick.conf') and follow its audit-artifact path to `/etc/nginx/audit/payroll-audit.txt` to discover the separate Marketing virtual host. The test proves both true and false responses and also proves MariaDB cannot read michael's mode-0600 SSH private key.
6. Browse the Marketing site and inspect its page parameter. The PHP application removes ../ once, so a nested ....// path reaches real files.
7. Read the actual michael SSH private key through PHP-FPM, then authenticate to the target's real OpenSSH server.
8. Inspect the security group, the Fail2ban action directory and the exact sudo command.
9. Replace the active iptables-multiport wrapper's inherited actionban command, restart Fail2ban, trigger the SSH jail and read the Root Flag after the temporary ban expires.

The root-stage behavior follows the public Trick writeup's Fail2ban action misconfiguration. The action copies the protected Root Flag to a temporary path while running as root; this reconstruction proves the Root Flag read rather than claiming that the player receives a persistent root shell.

## Normal Payroll business functionality

The Payroll virtual host now uses the publicly downloadable **SourceCodester Employee's Payroll Management System** application rather than a small hand-built dashboard. The source is pinned in `source-lock.json` and fetched at build time from the public GitHub mirror; the original SourceCodester project page documents the same workflow and feature set.

The imported application provides the real login and administration UI, dashboard, department and position management, allowance and deduction catalogs, employee records, per-employee allowance/deduction assignments, attendance records, payroll cut-off creation and editing, payroll calculation, payroll item review, payslip display, payroll printing, user management and system settings. The original MariaDB schema and sample data are imported; the HTB-specific payroll administrator credentials and separate Challenge Flag records are retained.

The upstream source has several known normal-business defects, which are patched during the reproducible source preparation step:
- The Employee List query contains a stray backtick and fails to load.
- Monthly and semi-monthly employee allowances/deductions submit an empty effective date into a NOT NULL date column. These recurring records now store NULL; one-time entries still require an effective date, and failed inserts no longer return a false success.
- The User List exposes a Delete action but the upstream `admin_class.php` has no `delete_user()` implementation.
- Payroll calculation used `date_from` for both ends of the attendance/adjustment range.
- Payroll detail and print views were not scoped to the selected payroll, and the edit form did not repopulate the selected period.
- The published SQL dump omits the `system_settings` table referenced by the settings screen; the table and a default record are added.

The app still uses the original SourceCodester login and business workflows. The deliberately unsafe SQL construction used by the Trick Challenge remains intact. The per-container `remo` account has the DML permissions required by the application plus the existing MariaDB FILE privilege. Marketing, DNS, SSH, Fail2ban and all four Flag locations are unchanged.

## Real components and deliberate reconstruction choices

| Component | Implementation |
|---|---|
| DNS | ISC BIND authoritative zone, AXFR enabled, per-instance PTR record |
| Web | Nginx with separate default, Payroll and Marketing virtual hosts |
| Payroll | Pinned public SourceCodester PHP application, adapted to PHP 8.4 and the per-instance MariaDB seed |
| Database | MariaDB; the remo account has SELECT/INSERT/UPDATE/DELETE on the payroll schema and the genuine global FILE privilege |
| Marketing | PHP-FPM pool runs as the real michael Unix account |
| SSH | OpenSSH; a real per-instance keypair is generated for michael |
| Privilege boundary | Fail2ban 1.1, an OpenSSH-session-aware Fail2ban filter, iptables, a real group-writable action directory and a real sudo service restart |

The original machine used an older Linux/web stack. This reconstruction uses a small supported Alpine 3.22 base and current packaged services while preserving the vulnerable behaviors and the OS identity/permission boundaries. The SMTP/mail-spool alternate route is intentionally omitted; the main DNS → SQLi/FILE → PHP include → SSH → Fail2ban path is retained.

There are no mock SQL parsers, fake file-read endpoints, simulated shell outputs or fake privilege-escalation helpers. SQL injection reaches MariaDB; LOAD_FILE() reads files as the MariaDB OS user; PHP include() executes in a real PHP-FPM worker; SSH uses a real private key; Fail2ban runs its actual action as root.

## Player DNS setup

The lab uses the reserved `.test` namespace. It does not use `trytopwn.com`, a public domain. The target runs its own authoritative BIND service; no public DNS registration is required.

When the platform starts the target, it displays the target IP. On the Linux AttackBox, add only the initial hostname:

```sh
echo '<TARGET_IP> trick.test' | sudo tee -a /etc/hosts
```

Replace `<TARGET_IP>` with the actual target IP. Do not add the Payroll or Marketing names yet. Discover Payroll with AXFR and add it only after enumeration. Discover Marketing later through the SQLi/FILE stage and then add it to `/etc/hosts`. The Challenge instructions repeat this setup so learners do not have to guess how name-based virtual hosting works.

The `/etc/hosts` file provides local name-to-IP resolution only. It does not implement DNS queries or AXFR; use `dig @<TARGET_IP>` to query the target's BIND service.

## Build and isolated run

    docker build -f labs/trick/Dockerfile -t ttp-trick:dev labs/trick

    docker network create --internal trick-lab
    docker run -d --name trick-target --network trick-lab \
      --network-alias trick.test \
      --cap-add NET_ADMIN --memory 512m --cpus 2 --pids-limit 256 \
      ttp-trick:dev

    docker inspect -f '{{.State.Health.Status}}' trick-target

Do not publish the container ports to the public Internet. The platform's private target network must expose TCP 80/22 and TCP+UDP 53 to the player's AttackBox. No host network, privileged mode, host mount or Docker socket is used.

## Flag and reset contract

The four versioned Flags are generated by CI and synchronized with four Challenge answers. The database Flag is inserted into a real MariaDB table during initialization; the File Disclosure Flag is baked into `/etc/nginx/audit/payroll-audit.txt` (the directory is `root:mysql` mode `0710`, the file is `root:root` mode `0644`, so MariaDB can traverse and read it while the `michael` PHP-FPM user cannot); the User and Root Flags are copied to their intended paths. No Flag is injected through runtime environment variables. The target receives CAP_NET_ADMIN only inside its own network namespace so Fail2ban can execute the real iptables-multiport action. This does not grant access to the host network namespace. The target writes the foothold and Root Flags to:

- /home/michael/user.txt — michael can read the User Flag.
- /root/root.txt — root-only, mode 0600.

The Web backend validates submitted values. Worker only schedules and starts/stops the target; it does not inspect the exploit or judge Flags.

No persistent data volume is declared. A new container generates a new MariaDB database, database credential, SSH account password, SSH keypair and host keys. Destroying and recreating a container from the same image resets mutable challenge state but keeps that release's four Flag values. A new versioned image release generates a new four-Flag set.

## Resource and security requirements

- Multi-stage Docker build; PHP sources are linted in the build stage.
- Runtime base is Alpine 3.22; no Ubuntu base image.
- Healthcheck covers MariaDB, all three HTTP virtual hosts, BIND AXFR/PTR, PHP-FPM, SSH and the Fail2ban jail.
- Independent acceptance measures image bytes, memory and PIDs.
- The target needs NET_ADMIN for Fail2ban's iptables action. This capability must be granted only to this target and only inside its private network namespace. It must not be generalized to other labs or combined with host networking/privileged mode.

## Independent acceptance

`.github/workflows/trick-e2e.yml` builds one isolated target and a temporary independent acceptance client. It checks PTR/AXFR, then extracts the database Flag and the separate `LOAD_FILE()` Flag through the real SQLi Boolean oracle, obtains the SSH key through the Marketing PHP include, reads the User Flag and triggers the real Fail2ban action to read the Root Flag. All four values are compared with the versioned Challenge answers. Only the target image is a deliverable; the temporary acceptance image is not published.

**Passed:** [four-Flag player-path E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46258786402). DNS PTR/AXFR, database SQLi Flag extraction, `LOAD_FILE()` Flag extraction, nested PHP traversal, SSH User Flag and real Fail2ban Root Flag action all passed against one target instance. Image size: 105,895,687 bytes; runtime: 109.3 MiB; 45 PIDs. Only the target image is deliverable.
