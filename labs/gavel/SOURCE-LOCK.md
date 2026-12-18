# Gavel source and reconstruction lock

## Public reference

- HTB machine: https://www.hackthebox.com/machines/gavel
- 0xdf walkthrough: https://0xdf.gitlab.io/2026/03/14/htb-gavel.html
- Community walkthrough: https://github.com/joohnny157/HackTheBox-notes/blob/main/Medium/Gavel.md

The original target's public behavior is reconstructed from the public application surface, the published exploitation path and the Lab's independent player E2E. This repository does not redistribute the original HTB image or claim byte-for-byte equivalence where the original custom source/binaries are unavailable.

## Runtime pins

| Component | Lab version / implementation | Fidelity note |
|---|---|---|
| OS | Ubuntu 22.04 | Matches the original platform family. |
| Web server | Apache 2.4 | Real HTTP service and PHP module. |
| PHP | PHP 8.1 | Real PDO and CLI execution. |
| Dynamic PHP functions | PECL runkit7 4.0.0a6 | Real Runkit extension; the stored auction rule is evaluated as PHP. |
| Database | MySQL Server from Ubuntu 22.04 packages | Real PDO/MySQL queries and stored Flag rows. |
| Remote access | OpenSSH Server | Real SSH daemon; `DenyUsers auctioneer` prevents remote login for the local auctioneer account. |
| Native maintenance client / daemon | `gavel-util` and `gaveld`, compiled from `labs/gavel/daemon/*.c` | Behavior/protocol reconstruction; not the original HTB ELF files. |

## Reconstructed vulnerability boundaries

1. **Inventory SQL injection:** the inventory page interpolates a user-controlled sort identifier while using PDO emulated prepares for the account placeholder. The Lab preserves the placeholder desynchronization behavior and keeps the audit Flag in the real MySQL `challenge_secrets` table.
2. **Runkit rule execution:** the auctioneer administration page stores a PHP rule. The normal bid handler dynamically defines and executes the rule using Runkit; the callback used by CI observes execution as `www-data`.
3. **Local account transition:** the recovered auctioneer credential is valid for local `su`, but the account is denied by sshd. The account belongs to `gavel-seller`, which grants access to the maintenance client.
4. **Unix-socket trust boundary:** `gavel-util` communicates with the root-owned `gaveld` over `/var/run/gaveld.sock`. The daemon trusts a caller-supplied `RULE_PATH` as a PHP CLI configuration path. A crafted readable PHP ini file changes the execution configuration used for the privileged rule.

## Four-Flag teaching design

- `flag01` (PDO SQLi) and `web` (Runkit) are TryToPwn-added teaching stages.
- `user` and `root` represent the original machine's conventional user/root objectives.
- The immutable release Manifest is the source of truth for image seeds and cumulative Challenge Flag answers.
- The release generator updates only `kind: flag` Quiz answers. Guided `kind: question` answers and Hints are preserved.

## Acceptance boundary

The dedicated workflow starts one target and one disposable non-root attacker on an internal Docker network. The attacker obtains all four exact Flags through the exposed HTTP entry point and callback observations; it does not use direct target filesystem reads to claim an exploit stage. The attacker also attempts SSH authentication as auctioneer using the recovered correct password and asserts that sshd returns Permission denied, then proves the same credential works for the intended local PTY-backed su transition. The workflow's Docker-side database update only expires an auction fixture so the normal-bid regression can be tested deterministically. Latest full evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/49448879117; the correct auctioneer password is rejected by SSH while PTY-backed local su succeeds.

The original custom native ELF implementations are not available in the public source evidence used for this reconstruction. The C client/daemon are explicit behavior reconstructions. Worker deployment and platform scheduling are outside this Lab acceptance.
