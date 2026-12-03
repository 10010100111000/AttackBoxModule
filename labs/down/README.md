# Down — single-container HTB Down Web-to-root reconstruction

**Status:** [PR #129](https://github.com/10010100111000/AttackBoxModule/pull/129) merged on 2026-12-02. The main-branch image workflow built and published `down-latest` successfully ([run 46960213740](https://github.com/10010100111000/AttackBoxModule/actions/runs/46960213740)). Release 0.3.0 **four-Flag independent full-chain E2E passed** ([run 46957566005](https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005)). The previous 0.2.0 two-Flag evidence is retained as history.

This is independently authored PHP based on the public HTB Down source excerpts, **not** an official HTB image.

## Provenance and real components

- Public original writeup with PHP route excerpts: https://0xdf.gitlab.io/2025/06/17/htb-down.html
- Official machine: https://www.hackthebox.com/machines/down
- Real upstream [Julynx/pswm](https://github.com/Julynx/pswm) v1.5 from commit `8509d42f`, GPL-2.0 and its license included. Its authentic `cryptocode`-encrypted vault is kept intact.
- Ubuntu 22.04, native Apache/PHP, curl, netcat-traditional, OpenSSH and sudo. Security patch revisions can differ from the original host.

## Real attack path

1. Public HTTP URL checker uses system `curl`. The prefix-only `http(s)://` regex does not prevent a second `file://` argument. Application source and a local file can be read.
2. The source reveals `?expertmode=tcp`. It checks `intval(port)`, but the raw port is passed to `nc`, allowing genuine command execution as `www-data`.
3. The target contains a genuine PSWM 1.5 vault under `/home/aleks/.local/share/pswm/pswm`; decrypt its real `cryptocode` ciphertext to recover the normal user's SSH password.
4. Use OpenSSH to sign in as `aleks` (non-root), then use its standard Ubuntu sudo authorization (password required) to obtain root in the **target container only**.

## Four independent versioned Flags

One Lab image serves **five Challenge documents**: one comprehensive four-quiz path plus four focused scenarios. Each stage has a distinct, immutable `0.3.0` seed.

| Stage | Flag seed | Target location | Intended identity / technique |
|---|---|---|---|
| 01: File Read | `flag01` | `/var/www/html/user_aeT1xa.txt` | Read through real curl `file://` |
| 02: Web Execution | `flag02` | `/home/www-data/web.txt` | Investigate netcat argument injection and `www-data` shell |
| 03: SSH User | `user` | `/home/aleks/user.txt` | Decrypt genuine PSWM vault, SSH in as `aleks` |
| 04: Root | `root` | `/root/root.txt` | Authenticate as `aleks` and use native sudo to UID 0 |

**Real security boundaries:** file01 and file02 are both readable by `www-data`. Therefore stage 02 is a **learning objective**, **not** a technical requirement for reading its Flag: using curl for both may also work. The SSH User Flag is `0400 aleks`, and the Root Flag is `0600 root`; those stages have actual Unix-user boundaries. Do not add artificial special-case endpoints or Flag unlocks just to enforce order. `flag01` intentionally preserves the discoverable original-style Web Flag path.

The five Challenge files are:

- `challenges/integrated/down/Down.md` — cumulative four Flag quizzes.
- `challenges/file-security/down/source-review.md` — File Read.
- `challenges/command-injection/down/tcp-shell.md` — Web Execution.
- `challenges/network-services/down/ssh-credential.md` — SSH User.
- `challenges/linux-privilege-escalation/down/vault-recovery.md` — Root.

## CI-baked Flags, no Worker injection

`scripts/generate_down_release.py --version 0.3.0` creates the versioned Manifest **once**, reuses it for identical release versions, and writes four seeds and the quiz answers across five Challenges. Its release workflow commits seeds, Manifest and answers together. The image copies them at build time; the target entrypoint only checks for non-empty files. It never randomizes at runtime.

Historical `0.1.0` and `0.2.0` manifests are preserved for audit, not reused for `0.3.0`. The tests launch one target and a separate non-root client that connects over a private Docker network. No host-privileged mode, nested Docker, Worker deployment or CI attacker image publication.

```bash
python3 scripts/generate_down_release.py --version 0.3.0
docker build -t ttp-down:dev -f labs/down/Dockerfile labs/down
docker run --rm -p 8080:80 -p 2222:22 ttp-down:dev
```

## Verification

`.github/workflows/down-e2e.yml` validates the release/quiz mapping and, over actual HTTP/SSH, retrieves all four Flags in the real chain. It also checks that `www-data` cannot read the SSH User Flag and that the ordinary SSH user cannot read Root without sudo.

**Measured on 0.3.0:** target image **92,433,014 bytes** (88.15 MiB), **14.66 MiB** RAM, **9 PIDs**. The full-chain E2E run proves all four distinct Flags via native components and actual HTTP/SSH; it does not test production Worker deployment. Main GHCR publication is not part of this PR.
