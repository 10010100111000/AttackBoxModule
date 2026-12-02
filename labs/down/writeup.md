# Down — author-only research and full attack-chain validation

Source of truth: [0xdf Down writeup](https://0xdf.gitlab.io/2025/06/17/htb-down.html), [official synopsis](https://www.hackthebox.com/machines/down), [Julynx/pswm v1.5](https://github.com/Julynx/pswm). Do not expose this walkthrough as player-facing Challenge content.

## Stage 1 — investigate HTTP
Nmap sees TCP 80/22. A normal URL request is fetched with the real `curl` command on the target. Its `User-Agent` reveals curl. Direct `file://` URL is blocked, but the PHP `^https?://` prefix check accepts a string starting with `http://` followed by a space and `file:///...`. Curl handles multiple URL arguments. Read `/proc/self/cwd/index.php`; identify the hidden `?expertmode=tcp` handler.

## Stage 2 — netcat argument injection
The extra TCP form validates `intval($_POST['port'])`, but calls `escapeshellcmd` with the raw `port`. Include a valid numeric port followed by netcat's `-e /bin/bash` argument and use a listener accessible on the target's network. The genuine netcat subprocess returns a www-data shell. The User Flag is `/var/www/html/user_aeT1xa.txt`. This flag can also be reached via `file://` because the original box likewise exposed it to www-data.

## Stage 3 — PSWM and lateral movement
Inspect `/home/aleks/.local/share/pswm/pswm`. The blob uses authentic PSWM 1.5, encrypted via `cryptocode`. With a candidate dictionary containing the original weak master password, `cryptocode.decrypt` returns original stored entries. Extract aleks' SSH password and login as non-root user. SSH is a real server, not a fake endpoint.

## Stage 4 — Root
A normal aleks shell is **not** root; `/root/root.txt` must be unreadable. Inspect `sudo -l`: the Ubuntu `sudo` group permits `(ALL:ALL) ALL`, but requires aleks' password. Use the normal sudo privilege elevation mechanism and read `/root/root.txt`. Root here means UID 0 **inside the target container**.

## Fidelity boundaries
The full PHP project was not published, so the Web interface is independently authored and only verified route semantics are reproduced. The original PSWM executable is vendored under GPL-2.0 with its full license. The ciphertext is the publicly disclosed original PSWM vault, not a made-up plaintext credentials file. Ubuntu package patch revisions are not pinned to vulnerable historical revisions because these are **application logic / permission issues**, not dependency-CVE conditions. No custom Root SUID helper, NOPASSWD override, runtime-generated Flags, container escape, or host access.
