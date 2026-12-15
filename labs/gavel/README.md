# Gavel Lab

**Source:** HTB Gavel (Linux, Medium). **Four-Flag independent network E2E: passed.** Target publication is handled separately from the CI acceptance.

One Ubuntu 22.04 target hosts Apache/PHP/MySQL/SSH and the native `gavel-util` / `gaveld` Unix-socket service.

## Normal auction business features

The original reconstruction had genuine MySQL auction rules and a working JSON bid endpoint, but clicking Place bid in a browser navigated away from the auction to a raw JSON response. The Bidding page now submits normal bids using fetch, displays the actual rule's success/rejection message, updates the visible current price and available coin balance, and remains on the auction page. Live auction listings now exclude lots whose closing time has passed, the bid handler rejects bids at the exact closing instant, and the two-minute anti-sniping extension is explained on the auction detail page. The underlying bid handler, real Runkit evaluation and all four Flag stages are unchanged. The Inventory page previously showed only its sort-column value and did not display a useful list; normal sorts now render real item names, descriptions and quantities, while the original untrusted PDO identifier interpolation is **unchanged for unexpected sort expressions**. Two example items are stored as ordinary inventory records for the existing auctioneer account. New users correctly see an empty inventory until they own something. The independent acceptance explicitly places a real bid on a separate auction and verifies normal inventory views before proving the original four Flag paths.

## Four progressive Flags

1. SQLi: Flag 01 is a private MySQL `challenge_secrets` row, retrieved through the PDO sort-identifier injection.
2. Web: Flag 02 is outside the web root at `/opt/gavel/flags/web.txt`; Runkit rule execution runs as `www-data`.
3. User: Flag 03 is `/home/auctioneer/user.txt`; the recovered credential works with `su`, while SSH denies `auctioneer`.
4. Root: Flag 04 is `/root/root.txt`; the native daemon accepts a readable `RULE_PATH` PHP ini override.

Flags 01 and 02 are TryToPwn teaching additions; the original machine's conventional objectives are User and Root. Build-time seed copies live in root-only `/root/.gavel-seed`; only the intended stage-specific paths are readable to the relevant service accounts, and the release manifest is not copied into the target image. See [`SOURCE-LOCK.md`](SOURCE-LOCK.md) for pinned components, original-source references and reconstruction boundaries.

## Services
- HTTP: port 80, virtual host `gavel.htb`.
- SSH: port 22.
- MySQL is local-only. PHP PDO connects over `/run/mysqld/mysqld.sock`, which avoids the observed Apache-to-loopback TCP permission error.
- `gaveld`: `/var/run/gaveld.sock`, `root:gavel-seller`, mode `0660`.
- `util-linux` provides `script` for the local PTY-backed `su` transition used by the User-stage acceptance.

## Local smoke test
```sh
docker build -t ttp-gavel -f labs/gavel/Dockerfile labs/gavel
docker run --rm -p 8080:80 -p 2222:22 ttp-gavel
curl -H 'Host: gavel.htb' http://127.0.0.1:8080/
```

## Challenge progression

Four cumulative Challenges share this single target and immutable 0.1.0 release: PDO Sort Order (SQLi), Auction Rules (Runkit), Auctioneer (local user pivot), and Complete (Unix-socket daemon / RULE_PATH). Each Challenge starts from the initial target state and repeats the preceding Flag stages. Each includes guided Questions with answers and Hints; the release generator synchronizes only Flag Quiz answers and preserves the knowledge Questions.

## Full-chain verification

- **Latest audit acceptance passed:** [Gavel single-instance four-Flag E2E #722](https://github.com/10010100111000/AttackBoxModule/actions/runs/49448413993), commit `46b634ade2f5aad1e3143002faad89d043ecbf20`.
- The CI starts exactly one actual Gavel target and a disposable independent non-root attacker on an internal Docker network; only the target image is a release artifact.
- The independent attacker obtains Flag 01 via the PDO SQL injection over HTTP, then verifies the exact Web, User and Root Flags via callbacks after Runkit execution, a PTY-backed authenticated `su` transition and the native `gavel-util`/`gaveld` `RULE_PATH` path. It now also proves over the network that sshd rejects the correct auctioneer password while local `su` accepts it. No direct Flag-file reads from CI on the target are counted as exploitation.
- The four generated Flag values match the image seeds and cumulative Challenge answers. The workflow also verifies normal bid behavior, expired-auction rejection, inventory rendering and the immutable release generator. The native client and daemon remain documented protocol/behavior reconstructions rather than copies of the original HTB ELF files.
