# Gavel Lab

**Source:** HTB Gavel (Linux, Medium). Initial reconstruction; do not publish until build and four-stage acceptance pass.

One Ubuntu 22.04 target hosts Apache/PHP/MySQL/SSH and the native `gavel-util` / `gaveld` Unix-socket service.

## Four progressive Flags

1. SQLi: Flag 01 is a private MySQL `challenge_secrets` row, retrieved through the PDO sort-identifier injection.
2. Web: Flag 02 is outside the web root at `/opt/gavel/flags/web.txt`; Runkit rule execution runs as `www-data`.
3. User: Flag 03 is `/home/auctioneer/user.txt`; the recovered credential works with `su`, while SSH denies `auctioneer`.
4. Root: Flag 04 is `/root/root.txt`; the native daemon accepts a readable `RULE_PATH` PHP ini override.

Flags 01 and 02 are TryToPwn teaching additions; the original machine's conventional objectives are User and Root. Build-time seed copies live in root-only `/root/.gavel-seed`; only the intended stage-specific paths are readable to the relevant service accounts, and the release manifest is not copied into the target image. See `docs/GAVEL_LAB_PLAN.md`.

## Services
- HTTP: port 80, virtual host `gavel.htb`.
- SSH: port 22.
- MySQL is local-only and bound to `127.0.0.1`; PHP PDO uses loopback TCP to avoid exposing the Unix socket to Apache's confined service context.
- `gaveld`: `/var/run/gaveld.sock`, `root:gavel-seller`, mode `0660`.
- `util-linux` provides `script` for the local PTY-backed `su` transition used by the User-stage acceptance.

## Local smoke test
```sh
docker build -t ttp-gavel -f labs/gavel/Dockerfile labs/gavel
docker run --rm -p 8080:80 -p 2222:22 ttp-gavel
curl -H 'Host: gavel.htb' http://127.0.0.1:8080/
```
