# HackNet manual player-path verification

This is the independent player-path acceptance procedure for an isolated HackNet instance. The standard build/smoke workflow does not execute the full attack chain. A separate, non-gating acceptance workflow runs a real Kali AttackBox and the target on a private Docker bridge, with no published HTTP or SSH ports. The steps below can also be repeated manually.

## Test boundary

- Use a normal, unprivileged AttackBox as the attacker.
- Access only the published HTTP and SSH ports.
- Do not use `docker exec`, target filesystem mounts, image-layer inspection, direct target database reads, or test-only routes to recover a Flag.
- Use a disposable target instance. The cache-poisoning step changes the real Django cache Header Registry entry and installs a temporary SSH key for the Sandy stage.
- Record the target image digest, target IP, time, client versions and each stage result.

## 1. Web: SSTI and the Web checkpoint

1. Add `<TARGET_IP> hacknet.trytopwn.test` to the attacker's hosts file and open `http://hacknet.trytopwn.test/`.
2. Register a normal player account and sign in.
3. Open the profile editor and change the player's username to a Django template expression, prefixed by a short unique marker so the rendered result can be identified in the `title` attribute. Use the expression `{{ users.values }}` to enumerate the real likes QuerySet.
4. Open `/likes/23`. If the player is not yet in that likes QuerySet, like Post #23 and request the likes fragment again.
5. Confirm the output contains the Mikey record (`backdoor_bandit`, email `mikey@hacknet.trytopwn.test`) and its plaintext account password. The same record contains the Web checkpoint value in `moderation_note`.
6. Submit the Web checkpoint Flag. Do not read the database or use the root-only seed file to obtain it.

Expected behavior: the payload is evaluated by Django's real template engine because the username is concatenated into the template source. The result comes from the real `SocialUser` QuerySet passed as `users`.

## 2. User: initial SSH foothold

1. Use the recovered Mikey credential to authenticate to SSH as `mikey`.
2. Confirm `id` reports UID 1000.
3. Read `/home/mikey/user.txt` and submit the User Flag.
4. Confirm Mikey cannot read `/root/root.txt`, `/root/hacknet-seed.json`, `/root/.hacknet-backup-flag`, or Sandy's home.

## 3. Sandy: FileBasedCache pickle deserialization

1. As Mikey, inspect `/var/tmp/django_cache`. Confirm the directory is owned by `sandy:www-data` and mode `0777`, while existing `.djcache` files are owned by Sandy and not writable by Mikey.
2. Request the normal authenticated `/explore` route to ensure Django has populated its cache files.
3. Use the exact URL-scoped Header Registry filename for `/explore`. Preserve that one original registry file by renaming it to a backup suffix that no longer ends in `.djcache`.
4. Write a valid Django FileBasedCache record to the original Header Registry path: a pickled expiry timestamp followed by a zlib-compressed pickle whose reduce action installs the attacker's SSH public key in `/home/sandy/.ssh/authorized_keys`. The payload must return `None` after the side effect so Django treats the registry as a cache miss.
5. Request `/explore` again. The expected result is HTTP 200: Django reads the expiry, deserializes the compressed payload under Gunicorn's Sandy identity, then treats the returned `None` as a cache miss and continues rendering the normal page. A 500 response is a failed acceptance result.
6. Authenticate over SSH as Sandy using the matching private key. Confirm `id` reports UID 1001.
7. Read `/home/sandy/.local/share/.cache/assessment.marker` and submit the Sandy checkpoint Flag.

Expected behavior: the payload executes as the real Gunicorn process user `sandy`, not as root or as Mikey. The target's cache cleanup job runs every five minutes; the cache TTL is 60 seconds.

## 4. Backup: GPG and SQL snapshot analysis

1. As Sandy, retrieve `/home/sandy/.gnupg/private-keys-v1.d/armored_key.asc` and the three encrypted files in `/var/www/HackNet/backups/` using SFTP.
2. Run `gpg2john` against the armored private key and use John the Ripper Jumbo's native `gpg` format with the RockYou wordlist to recover its passphrase. The generated OpenPGP secret-key hash is not compatible with Hashcat mode 17010; do not treat a Hashcat parser error as a successful crack.
3. Import the armored key into a temporary local GPG home and decrypt `backup01.sql.gpg`, `backup02.sql.gpg`, and `backup03.sql.gpg`.
4. Compare the snapshots. The baseline has 41 original historical message rows; backup02 adds messages 47–53; backup03 adds message 54.
5. In backup02, recover the Backup checkpoint marker from message 53 and the Linux root credential from message 50. Confirm neither is present in backup01. Confirm backup03 preserves the backup02 additions and adds the follow-up message.
6. Submit the Backup checkpoint Flag.

Expected behavior: GPG decryption must use the recovered private-key passphrase. Do not read root-only files or use the active database to obtain the root credential or Backup Flag.

## Optional network-only verifier

The repository includes `tests/player_path.py` and the `tests/run_player_path.py` compatibility launcher. Together they automate the player-side HTTP, SSH, SFTP, GPG and John Jumbo sequence. From an AttackBox with `requests`, `paramiko`, `gpg`, `gpg2john`, `john` (Jumbo) and a local RockYou wordlist installed, run the launcher against a disposable instance:

```sh
python3 labs/hacknet/tests/run_player_path.py --base-url http://<TARGET_IP> --ssh-host <TARGET_IP> --ssh-port 22 --http-host hacknet.trytopwn.test --wordlist /usr/share/wordlists/rockyou.txt
```

The launcher accepts a reachable target address, while the isolated workflow uses the internal Docker hostname `hacknet-target`. It prints stage results but never prints recovered Flag values. It temporarily modifies the target cache and Sandy's `authorized_keys`; never run it against a shared or production instance.

## 5. Root: credential reuse

1. Use the root credential recovered from the backup difference to authenticate over SSH as `root`.
2. Confirm `id` reports UID 0.
3. Read `/root/root.txt` and submit the Root Flag.

## Acceptance record

Record one result for each checkpoint:

| Stage | Required evidence | Result |
|---|---|---|
| Web | HTTP SSTI output includes Mikey record and Web marker | PASS |
| User | Mikey SSH login and User Flag | PASS |
| Sandy | Cache pickle executes as Sandy; Sandy SSH and marker | PASS |
| Backup | GPG key cracked with John Jumbo; three SQL snapshots decrypted and diffed | PASS |
| Root | Root SSH login and Root Flag | PASS |

**Verified:** [isolated private-network player-path run #47640765334](https://github.com/10010100111000/AttackBoxModule/actions/runs/47640765334). All five stages passed through the player-facing HTTP, SSH and SFTP services on a clean target after Explore cache isolation was changed to vary by Cookie. The real FileBasedCache Header Registry path remained exploitable. The runner used an independent Kali AttackBox container; the target exposed no host-published ports. The temporary containers and private network were destroyed after the run.
