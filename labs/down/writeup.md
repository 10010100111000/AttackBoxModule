# Down — author-only full-chain validation notes

Sources: https://0xdf.gitlab.io/2025/06/17/htb-down.html ; https://www.hackthebox.com/machines/down ; https://github.com/Julynx/pswm

The 0.3.0 reconstruction preserves the **real** PHP → curl, netcat → www-data, genuine PSWM/cryptocode → SSH, and standard sudo → root chain. The complete original PHP application is not publicly distributed; we independently authored the interface around source-verified mechanics.

## 01: curl file-read

POST a normal URL to `/index.php`. The PHP prefix check accepts an `http://`-prefixed string, but shell argument handling sends multiple URL arguments to native curl. A second `file://` URL can reveal `/proc/self/cwd/index.php` and the Flag at `/var/www/html/user_aeT1xa.txt`. The file's contents are versioned `flag01`. In the original machine the Web-level Flag is likewise readable to the Web account.

## 02: Real Web execution

PHP source reveals `?expertmode=tcp`. The parameter `port` is checked through `intval`, but its raw value enters the netcat command. The actual `nc` executable supports `-e` and can connect to an attacker listener. This yields a `www-data` shell. `/home/www-data/web.txt` contains a different `flag02`. The file is readable to the same Web account as curl; **it is possible to read this second Flag through curl as well**. Do not claim Shell is enforced solely by Unix ACLs.

## 03: SSH account

The original PSWM vault is present at `/home/aleks/.local/share/pswm/pswm`, stored in actual cryptocode-encrypted format. The original master key can be recovered through candidate guessing. Use real PSWM semantics to recover aleks' account password, then log in to actual OpenSSH as `aleks`. This account can read `/home/aleks/user.txt` with a unique versioned `user` Flag (`0400` owned by aleks). Web account cannot read this third Flag.

## 04: Root

The aleks user belongs to the system sudo group. The real sudo policy requires authentication for `(ALL:ALL) ALL`. Run an authorized elevated command and read `/root/root.txt`, a separate `root` Flag (`0600` owned by root). SSH alone cannot read it.

## Reuse / provenance / constraints

`Down.md` contains all four quizzes. `source-review.md`, `tcp-shell.md`, `ssh-credential.md`, and `vault-recovery.md` each focus on a single stage. Every file uses `lab: down` and the same immutable 0.3.0 Flag set; there is only one Docker target instance.

The historical 0.2.0 full-chain independent E2E is recorded at https://github.com/10010100111000/AttackBoxModule/actions/runs/46953738789. 0.3.0 must pass its **own** independent CI before being described as validated. A local target-root shell does not grant host-root access.
