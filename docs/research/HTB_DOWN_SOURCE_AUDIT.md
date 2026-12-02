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
| Flag scheme | Web-accessible user and root-only root | Two CI-baked versioned TTP Flags | User file name remains discoverable via original mechanism |

No source-level upstream application distribution has been verified; do not describe the independently authored PHP UI as recovered original source. PR remains draft for review; dedicated full chain CI run 46953236538 passed for commit 7aadc39e26a30a2dec445f0cda3ff9b552c53c87. Generic image build must pass on final source before merging.

**Measured target:** 92,430,166 bytes (88.15 MiB), 14.54 MiB RAM and 9 PIDs. Measured binaries: Apache/2.4.52 (Ubuntu), curl 7.81.0, OpenSSH 8.9p1 Ubuntu-3ubuntu0.18 and PHP 8.1.2-1ubuntu2.29.
