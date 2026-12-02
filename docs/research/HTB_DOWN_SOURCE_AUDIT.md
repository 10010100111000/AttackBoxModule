# HTB Down reproduction source audit

- Official machine: https://www.hackthebox.com/machines/down
- 0xdf public original PHP route excerpts, service fingerprints and full user-to-root path: https://0xdf.gitlab.io/2025/06/17/htb-down.html
- Upstream pswm Python 1.5 under GPL-2.0: https://github.com/Julynx/pswm/blob/8509d42f726f8f6aeb8eb3e7eeb050c8a51d051d/pswm
- Reproduction branch and PR: https://github.com/10010100111000/AttackBoxModule/pull/129

| Evidence | Original | Current reproduction | Caveat |
|---|---|---|---|
| Host OS | Ubuntu 22.04 | Ubuntu 22.04 | Base maintained apt updates |
| Services | Apache 2.4.52, SSH 8.9p1, curl 7.81.0 | Ubuntu apt packages for Apache/PHP/SSH/curl | Full Ubuntu security build revision differs |
| First bug | curl multi-URL argument boundary after HTTP-prefix regex | Real system curl invoked from PHP | Independently authored HTML/PHP shell |
| Second bug | netcat port parameter injection via `intval` versus raw value | Real netcat-traditional `-e` | Real UID 33 process |
| Vault | /home/aleks/.local/share/pswm/pswm | Original public ciphertext and upstream PSWM 1.5 Python program | Non-secret weak master password as original |
| User pivot | PSWM decrypt -> aleks SSH | Real OpenSSH password authentication | Static reference credentials |
| Root | aleks standard sudo group | Ubuntu sudo policy, password required | UID 0 in target container |
| Flag scheme | Original Web User and root-only root | Four CI-baked 0.3.0 staged TTP Flags | File-read + Web Shell share www-data UID, SSH and Root enforce distinct identities |

No source-level upstream application distribution has been verified; do not describe the independently authored PHP UI as recovered original source. PR #129 is open for review; its older 0.2.0 dedicated full chain CI run 46953236538 passed for commit 7aadc39e26a30a2dec445f0cda3ff9b552c53c87. Generic image build must pass on final source before merging.

**Measured target:** 92,430,166 bytes (88.15 MiB), 14.54 MiB RAM and 9 PIDs. Measured binaries: Apache/2.4.52 (Ubuntu), curl 7.81.0, OpenSSH 8.9p1 Ubuntu-3ubuntu0.18 and PHP 8.1.2-1ubuntu2.29.

## 0.3.0 focused assessments

- `flag01` is readable through native curl file read, `/var/www/html/user_aeT1xa.txt`.
- `flag02` is in `/home/www-data/web.txt`; real netcat Shell can read it, but curl may too because both processes have the same UID. No artificial stage locking is claimed.
- `user` is in `/home/aleks/user.txt` (0400 owned by aleks), only accessible after a real account boundary.
- `root` is in `/root/root.txt` (0600 root), protected from aleks until normal sudo authentication.
- Release version `0.3.0` has four independent Flag values and five Challenge mappings. Old 0.1.0 and 0.2.0 Manifests are kept as history.
- 0.3.0's dedicated real network E2E **passed**: https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005. Measured target image **92,433,014 bytes**, **14.66 MiB** memory and **9 PIDs**; earlier 0.2.0 measurements above are historical.
