# HTB Cronos — source-backed one-container reconstruction

**Status:** [PR #134](https://github.com/10010100111000/AttackBoxModule/pull/134) merged on 2026-12-02. The main-branch image workflow built and published `cronos-latest` successfully ([run 46964851996](https://github.com/10010100111000/AttackBoxModule/actions/runs/46964851996)). Four-stage independent full-chain E2E passed ([run 46963748238](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238)). Independent reproduction, not a redistribution of the original HTB VM or its visual assets.

## Public primary sources
- https://0xdf.gitlab.io/2020/04/14/htb-cronos.html
- https://davidhamann.de/2020/02/02/htb-writeup-cronos/

## Public website

The public `cronos.test` and `www.cronos.test` hosts now serve the original-style minimal Cronos landing page through the real Laravel application: a centered Cronos wordmark and working links to Laravel Documentation, Laracasts, Laravel News, Forge and GitHub. The IP address still serves the Apache default page, and `admin.cronos.test` remains a separate PHP login portal. The page is intentionally sparse, matching the original public site rather than inventing unrelated marketing features.

## Target services
- **BIND9**, authoritative DNS on both TCP/UDP 53. Dynamic `cronos.test` forward zone and matching reverse /24 PTR zone assembled from the **actual Docker address**, AXFR allowed.
- **Apache** on port 80: default IP page, `cronos.test`/ `www.cronos.test` real Laravel website, and `admin.cronos.test` PHP authentication portal.
- **MariaDB** on local Unix socket; real `mysqli_query` concatenated-auth SQL injection (not fake authentication). One user row mirrors the original authentication count condition.
- **Actual** `ping`/`traceroute` command execution through PHP; original source-confirmed unsafe concatenation of `command` and `host`.
- **Real Laravel 13 app and Artisan**, installed using Composer in build stage. The original PHP cron task runs as root every minute, while `/var/www/laravel/artisan` is owned by www-data (actual file permissions).
- **OpenSSH** 22/tcp for original reconnaissance fingerprint; not a forced challenge requirement.

Original VM ran Ubuntu 16.04 with Apache 2.4.18, BIND 9.10, PHP 7-era Laravel and MySQL 5.7. This independent reconstruction uses Ubuntu 24.04 / PHP 8.3 / MariaDB / Laravel 13. **The vulnerable conditions are application-side SQL construction, command concatenation and cron file permissions** and do not require outdated binary CVEs. Laravel 13 is a genuine framework and `artisan` a real executable, but is not the original Laravel version; no exact-version claim is made.

## Flag / Challenge reuse

Four independently seeded `0.1.0` Flags, in a single Lab container, reused across five documents:

| Stage | Source/location | Purpose |
|---|---|---|
| DNS | real zone TXT `_stage.cronos.test` | Zone transfer/asset discovery |
| SQL | actual `admin.notices` MariaDB row, rendered inside authenticated admin page | SQL auth bypass |
| User | `/home/noulis/user.txt`, readable by www-data | actual command execution |
| Root | `/root/root.txt` (root only) | root cron execution of writable Laravel artisan |

The extra DNS and SQL Flags are TryToPwn learning objectives; not part of the original two-Flag HTB scoring. No invented mock endpoints or technical unlock gates. Generator: `python3 scripts/generate_cronos_release.py --version 0.1.0`. It creates or reuses an immutable manifest and synchronizes exact image seeds + five quiz documents. Flags are **not generated when the container starts**.

## Player DNS/hosts
The target's DNS server resolves `cronos.test` and its subdomains and supports AXFR. Players may configure their local DNS to use the target for this zone, or use `hosts` for the **names they discover**. The Challenge does not give away `admin.cronos.test`. Do not use original `.htb` domains. Container IP is discovered dynamically at each startup and written to the real BIND zone before it starts.

## Commands

```sh
python3 scripts/generate_cronos_release.py --version 0.1.0
docker build -t ttp-cronos:dev -f labs/cronos/Dockerfile labs/cronos
docker run --rm -p 8080:80 -p 2222:22 -p 5353:53/tcp -p 5353:53/udp ttp-cronos:dev
```

Using host port 5353 is useful for **local** testing, but the production target exposes standard port 53 inside its dedicated sandbox network. Verify zone transfer on TCP port 53 and regular DNS on UDP port 53. No Worker configuration is supplied or validated.

## Acceptance
`.github/workflows/cronos-e2e.yml` builds one target image and a temporary non-root network-only client, verifies real DNS AXFR + PTR, default/Laravel/admin Apache VHosts, wrong-password login failure, live MariaDB SQLi, system ping and command execution as www-data, and root-only cron behavior via modified genuine Artisan. The root test takes at most one cron minute after modification plus scheduling tolerance. Production delivery includes only the target image, never the attacker image.

Current four-stage E2E: [run 46963748238](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238) (**Success** at commit cdd23178), including genuine BIND TCP AXFR/PTR, native MySQL/PHP login bypass, normal ping host-field command injection, www-data permission check, writable real Artisan executed by root cron and exact Root Flag. Generic image build/smoke: [run 46963748233](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748233) (**Success**). **Measured:** image 145,685,786 bytes (138.94 MiB), 146.3 MiB runtime memory, 32 PIDs, Laravel Framework 13.45.0. These CI observations do not verify Worker deployment.

**Permission validation:** the image build verifies that the real www-data account can traverse the home directory and read the target user Flag file. The root Flag remains root-only. This accommodates Ubuntu's private-home defaults without a fake endpoint.

**Network-none smoke compatibility:** If an isolated CI container has no non-loopback IPv4, the real BIND zone is initialized against 127.0.0.1 solely for local smoke checks. In the real sandbox Docker network, the zone uses the container's actual IPv4 address; authoritative DNS and AXFR remain real.
