# Gavel — Lab Production Plan

**Status note (2026-12-03):** Gavel is implemented on `main`, with all four Flags verified via independent single-instance full-chain E2E ([CI #46954403407](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407)). Four cumulative Challenges share one image. The `lab/gavel-single-machine` branch mentioned below is historical. For live status see [`catalog/web-curriculum.json`](../catalog/web-curriculum.json). Do not combine Gavel with Conversor.

**Reference:** HTB Gavel — Linux, Medium, released 29 Nov 2025.  
**Primary research:** [0xdf — HTB: Gavel](https://0xdf.gitlab.io/2026/03/14/htb-gavel.html)  
**Official machine:** [Hack The Box — Gavel](https://www.hackthebox.com/machines/gavel)

## 1. Selection rationale

Gavel is a strong non-Java candidate with a coherent Web-to-root path and several real, distinct learning stages:

- PHP auction application backed by MySQL.
- Exposed Git metadata for source recovery.
- A PDO prepared-statement SQL injection in the inventory sort expression.
- Dynamic PHP function creation through the real runkit extension.
- Credential recovery and a constrained local-user transition.
- A custom native Unix-socket daemon and client, with a PHP CLI sandbox configuration flaw.

Bamboo was not selected despite its earlier queue position: its PaperCut NG application adds a substantial Java runtime and higher reconstruction cost. Gavel better fits the current non-Java priority.

## 2. Evidence-backed target model

The public writeup establishes the following behavior:

| Component | Evidence / implementation requirement |
|---|---|
| OS | Ubuntu 22.04.5 LTS is observed in the root shell |
| HTTP | Apache httpd 2.4.52 |
| SSH | OpenSSH 8.9p1 on Ubuntu |
| Application | PHP auction site at `gavel.htb` |
| Database | MySQL, accessed through PHP PDO |
| Source exposure | Publicly accessible `.git/` directory |
| Web RCE | `bid_handler.php` uses `runkit_function_add()` to execute the auction rule |
| Local user | `auctioneer`; SSH explicitly denies this account, but its password works with `su` |
| Privilege escalation | `gavel-util` sends requests to root-owned `gaveld` over `/var/run/gaveld.sock` |
| Sandbox | Root daemon invokes PHP CLI with a restrictive `php.ini`; `file_put_contents` remains enabled |
| Intended root path | `gavel-util` forwards `RULE_PATH`; `gaveld` accepts a readable PHP ini path and uses it for the next rule execution |

The article demonstrates the SQLi on PHP 8.x and notes that the NULL-byte detail is needed for PHP 8.4, while the target behavior works without it on PHP 8.3 and earlier. The exact original PHP patch version and MySQL patch version are not independently established by the available source. Do not claim an exact original version until verified. The initial reproduction baseline will use the Ubuntu 22.04 PHP 8.1 package line and PECL runkit7 4.0.0a6, with opcache disabled for the dynamic function manipulation path. PECL's changelog records PHP 8.1 build fixes in 4.0.0a3 and later PHP 8.2 fixes in 4.0.0a6. This is a source-pinned reproduction choice, not a claim that the original host's exact package version is known.

## 3. Reconstructed player path

1. Enumerate HTTP and SSH; discover the `gavel.htb` virtual host and add the training hostname to the player's hosts file.
2. Discover the exposed Git metadata and recover the PHP application source.
3. Register a normal account and inspect the auction / inventory functionality.
4. Exploit the inventory query's unsafe SQL identifier construction and PDO placeholder interaction to enumerate the MySQL database.
5. Recover the `auctioneer` bcrypt hash and crack it using the intended wordlist.
6. Log in to the auctioneer admin panel, alter an auction rule, and trigger the real runkit-backed PHP execution through a bid request. The resulting shell runs as `www-data`.
7. Use the recovered password to transition from the Web foothold to `auctioneer` with `su`. Preserve the SSH `DenyUsers auctioneer` behavior; do not make direct SSH login the intended route.
8. Inspect the native `gavel-util` client, its Unix-socket protocol and the root-owned `gaveld` daemon.
9. Identify the `RULE_PATH` environment value passed by the client. Point it to a readable permissive PHP ini file and submit a second rule to obtain root execution.

The inventory `user_id` parameter also permits an IDOR-style read of another user's inventory. The writeup explicitly identifies it as outside the intended solve path. Record it as a possible additional Challenge only after the core Lab is complete; do not let it replace or shortcut the main SQLi objective.

## 4. Challenge and four-Flag design

One target image is shared by **four independently selectable, cumulative Challenges**. There is no cross-Challenge auto-unlock. Each later Challenge repeats the earlier answers in order, so learners can start any Challenge directly while the progression remains explicit.

| Challenge | Category | Ordered answers | Learning boundary |
|---|---|---:|---|
| Gavel SQL Injection | Web Security | Flag 01 | Exposed Git source → real PDO prepared-statement SQLi → extract the dedicated database challenge record and auctioneer hash |
| Gavel Web | Web Security | Flag 01, Flag 02 | Repeat SQLi and credential recovery → authenticate to the admin panel → real Runkit-backed PHP execution as `www-data` |
| Gavel User | Linux Privilege Escalation | Flag 01, Flag 02, Flag 03 | Repeat Web stages → use `su` to become `auctioneer` |
| Gavel Complete | Linux Privilege Escalation | Flag 01, Flag 02, Flag 03, Flag 04 | Repeat earlier stages → analyze and exploit `gavel-util` / `gaveld` and the `RULE_PATH` PHP CLI sandbox boundary |

### Flag placement

- **Flag 01 — SQLi:** a dedicated row/column in a private `challenge_secrets` table in the real MySQL database. It is not rendered by ordinary application pages and is retrieved through the vulnerable inventory query's SQLi data-extraction behavior. The same database principal used by the vulnerable endpoint must be able to read it. Acceptance must prove the flag is obtained through SQLi, not a new debug endpoint or direct database access from the test harness.
- **Flag 02 — Web RCE:** a dedicated file outside the document root, readable by `www-data` after the real Runkit PHP execution.
- **Flag 03 — User:** `/home/auctioneer/user.txt`, readable only by `auctioneer`.
- **Flag 04 — Root:** `/root/root.txt`, readable only by root.

Flag 01 is a TryToPwn learning-stage addition placed in the real database; Flag 02 is a TryToPwn learning-stage addition at the real Web execution boundary. The original machine writeups document the conventional User and Root objectives, not these extra staged Flags. Keep the additions and their locations explicit. Generate all four distinct Flags in CI, bake database/file seeds into the final image, and synchronize the four Challenge answer sequences through one versioned release manifest. Do not add runtime randomization or Worker-side Flag injection.

## 5. Runtime reconstruction

Build one Linux Docker target image containing:

- Ubuntu 22.04 base, Apache 2.4.52 package line, PHP 8.1 CLI/Apache SAPI with PDO MySQL, MySQL 8.0 bound to loopback only (PDO connects to `127.0.0.1`), and OpenSSH.
- The real runkit7 extension, pinned to PECL 4.0.0a6. Verify the legacy `runkit_function_add()` / `runkit_function_remove()` aliases work in Apache PHP and disable opcache for the dynamic-function path.
- OpenSSH with `DenyUsers auctioneer`; `auctioneer` still has a valid local password and can be reached through `su` from the Web shell.
- A native C `gavel-util` client and native C `gaveld` daemon. The client parses a flat YAML item file with libyaml, collects the `RULE_PATH` environment variable, serializes a JSON request with json-c and sends it to `/var/run/gaveld.sock` using a 4-byte big-endian JSON-length prefix followed by JSON and (for `submit`) the YAML body. The daemon uses `SO_PEERCRED` to require a `gavel-seller` group member, validates the six required YAML keys, and handles `submit`, `stats`, and `invoice` operations.
- Root-owned `gaveld`; the Unix socket is owned by `root:gavel-seller`, mode `0660`; `auctioneer` belongs to `gavel-seller`. Keep the daemon and client as actual compiled native programs, not shell wrappers.
- `gaveld` executes the submitted PHP `rule` body in a child PHP CLI process with the restrictive `/opt/gavel/.config/php/php.ini`. Preserve `file_put_contents` while disabling the command-execution and file/network functions documented by the source research. Preserve the `RULE_PATH` selection behavior: if the client supplies a readable regular file path in the JSON `env` object, the daemon uses it instead of the default ini.
- The exposed `.git/` application metadata and the `gavel.htb` virtual-host discovery behavior.

The custom binaries must reproduce the observed client/daemon protocol and trust boundary, including the peer-credential check and PHP sandbox invocation. Do not replace them with a shell script, a fake command, or a web API. Preserve a single target host; multiple services inside that host are expected.

## 6. CI and release acceptance

Follow the repository's current policy:

- Build the target image.
- Verify versioned Flag manifest, image seed files and all Challenge answers match.
- Start one target container and require a healthy state.
- Verify the auction home page responds, MySQL is ready, SSH is listening, the daemon process and Unix socket exist, and Flag ownership/modes are correct.
- Validate PHP/runkit loading and the expected native binaries are present.
- Run the dedicated isolated attacker E2E against exactly one Gavel target container. The attacker must reach each Flag through the real HTTP/PDO/Runkit/local-user/native-daemon chain and verify the exact SQLi Flag in the HTTP response and the Web/User/Root Flag values via out-of-band callbacks; it must not read target files or query MySQL directly.
- Keep the attacker container and target container on a private Docker network with no external connectivity. Do not publish the attacker image or add a second target instance.
- CI also checks image build, startup/health, Flag synchronization, ports and critical service paths. Worker deployment and platform grading remain out of scope.

After merge to `main`, the existing lab image workflow should build and publish the image. Worker deployment is outside this repository task.

## 7. Implementation order

1. Pin and build the Ubuntu / Apache / PHP / runkit7 / MySQL dependency baseline.
2. Implement the auction application, database seed and exposed Git metadata; prove the SQLi and runkit behavior using isolated local checks during development.
3. Implement the native `gavel-util` / `gaveld` protocol and PHP sandbox behavior.
4. Add the four versioned Flags (Flag 01 DB-backed, Flags 02–04 file-backed) and four cumulative Challenge records.
5. Add smoke/health CI, source-lock evidence and the player-facing `writeup.md`.
6. Measure final image size, runtime memory, PID count and startup time; record the actual results.

## 8. Open evidence items

- Confirm the exact original PHP version if a reliable source becomes available.
- Confirm the runkit7 release and legacy function aliases against PHP 8.1 in the actual image build.
- Pin the exact upstream source/version for all installed components; distinguish observed original versions from reproduction pins.
- Ensure the SQLi and RCE are caused by the real PHP/PDO/runkit behavior, and that the Root path is caused by the native daemon's real environment/config handling.
