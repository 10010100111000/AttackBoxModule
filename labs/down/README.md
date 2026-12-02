# Down — single-container HTB Down Web-to-root reconstruction

**Status:** PR #129, draft, **complete new E2E result pending**. This is an independent reconstruction, **not** the official HTB image or distributed original PHP source.

## Upstream evidence
- Official machine synopsis: https://www.hackthebox.com/machines/down
- 0xdf original attack path and PHP code excerpts: https://0xdf.gitlab.io/2025/06/17/htb-down.html
- Genuine upstream password manager: https://github.com/Julynx/pswm (v1.5; upstream commit `8509d42f726f8f6aeb8eb3e7eeb050c8a51d051d`, GPL-2.0; unmodified vendor program and license included)
- The `cryptocode` dependency is pinned to v0.1; `prettytable` v3.7.0.
- Original host was Ubuntu 22.04, Apache 2.4.52, curl 7.81.0, OpenSSH 8.9p1. This runtime uses Ubuntu 22.04 apt packages; **Ubuntu security revision numbers may differ**. CI reports the installed binaries; they are not presented as exact old patch releases.

## Authentic attack path
1. The HTTP 80 checker runs **system curl**. The URL-prefix regex validates only the beginning while shell command handling leaves spaces as separate arguments.
2. Multi-URL curl calls permit `file://` local-file reads (including application source).
3. That PHP source reveals `?expertmode=tcp`. It validates `intval(port)` but passes the original raw value to **netcat-traditional**, allowing `-e /bin/bash` and www-data shell.
4. The original-style User Flag is readable by www-data from `/var/www/html/user_aeT1xa.txt`. As in the upstream box, source/file-reading can discover it without a shell. This is **not** a forced two-step lock.
5. The genuine PSWM 1.5 program is installed as `/usr/bin/pswm`. The original publicly documented encrypted PSWM blob sits under `/home/aleks/.local/share/pswm/pswm`, with readable permissions. It is actual `cryptocode` ciphertext; recovering the master password permits decryption of aleks' system password.
6. OpenSSH password authentication enters real non-root user `aleks` (UID 1000). Membership in standard Ubuntu `sudo` group grants `(ALL : ALL) ALL` **with a password**, not NOPASSWD.
7. `sudo` obtains UID 0 and reads the Root Flag from `/root/root.txt` (0600).

## Challenges / versioned Flags
One image and one running target serve three Challenge documents:
- `challenges/integrated/down/Down.md`: User then Root Flags (cumulative original machine).
- `challenges/file-security/down/source-review.md`: focused original User Flag, file-read objective.
- `challenges/linux-privilege-escalation/down/vault-recovery.md`: focused Root Flag after Web foothold.

Two distinct baked, versioned static values. `scripts/generate_down_release.py --version 0.2.0` reuses the existing immutable `flags/releases/0.2.0.json`, syncs `flags/user.txt`, `flags/root.txt` and all Challenge quiz answers. A new version creates a fresh random pair **in CI / release workflow**, not on Worker startup. Legacy 0.1.0 Web-only manifest is kept for history and cannot be released under the newer schema.

## Container and isolation
- One Ubuntu 22.04 image, HTTP 80 and SSH 22; Apache and SSH run inside the target; no nested Docker, elevated capability, host escalation, host mount or Worker injection.
- Target root is **container root**, never the Docker host root.
- Web User Flag is readable by `www-data`; PSWM vault is readable to lower-privilege users by original design; `/root/root.txt` is owner-only.
- Build context excludes test clients. Attacker E2E image uses UID 10001 and is never published as a Lab image.
- `HEALTHCHECK` checks both HTTP and SSH. E2E uses one isolated Docker network and one target instance.

```sh
python3 scripts/generate_down_release.py --version 0.2.0
docker build -t ttp-down:dev -f labs/down/Dockerfile labs/down
docker run --rm -p 8080:80 -p 2222:22 ttp-down:dev
```

## Verification and resource metrics
`.github/workflows/down-e2e.yml` checks seed/quiz consistency, service version logs, health, **native curl file read**, **real nc RCE**, **PSWM cryptocode decrypt**, **SSH password authentication**, **failed unprivileged Root Flag read**, and **real sudo UID 0 and Root Flag**.

The earlier 0.1.0 Web-only E2E passing does not validate these new stages. Do not mark complete or merge until the new dedicated E2E and image CI have both passed. Record image size, actual memory/PIDs and installed package patch levels from new CI, rather than reusing Debian figures.

GPL-2.0 PSWM source is included unchanged in `vendor/pswm` with its upstream `vendor/LICENSE`. The Web page and stylesheet are independently written, not verbatim upstream proprietary assets.
