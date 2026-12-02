# HTB Gavel — Solution Notes

> **E2E verified:** All four checkpoints passed on a single actual target with an independent non-root attacker. [GitHub Actions evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407) (commit `c9ed54a0f77da212956569d256e3f7b2deffb1f9`). Flag 01 is obtained directly through SQLi; Web/User/Root are validated with exact Flag callbacks. This is a walkthrough of the intended path, not a claim that every alternate attack technique has been tested.

## 1. Recon and source recovery

Enumerate the target and add the discovered virtual host to the attacker's hosts file:

```text
gavel.htb
```

The web application exposes its Git metadata. Recover the repository from `http://gavel.htb/.git/` and inspect the inventory query, authentication logic, admin panel and bid handler.

The vulnerable inventory query interpolates a user-controlled sort identifier inside backticks while using PDO emulated prepares for the `user_id` value. The backtick identifier and placeholder parser can be made to disagree.

## 2. SQL injection — Flag 01 and auctioneer credential

Register an ordinary account and authenticate. Submit the crafted `sort` and `user_id` parameters to `inventory.php` using POST. The `sort` value contains an escaped question mark and SQL comment; the `user_id` value closes the identifier and supplies a derived-table query.

Use the injection to retrieve the `inventory_audit` row from `challenge_secrets`. Repeat it against `users` to retrieve the `auctioneer` bcrypt hash. Crack the hash with a bcrypt-capable tool (Hashcat mode 3200 or John).

The recovered lab credential is reused by the local `auctioneer` account.

## 3. Runkit PHP execution — Flag 02

Log in to the auctioneer admin panel. The panel updates the PHP rule stored with each auction. The bid handler registers that stored rule body with `runkit_function_add()` and invokes it as `ruleCheck()` during a normal bid.

Replace one auction rule with a PHP body that reads `/opt/gavel/flags/web.txt` and sends its contents to an attacker-controlled HTTP callback. Then submit a bid to execute the rule. The rule runs in the Apache PHP context as `www-data`.

Changing the rule alone does not execute it; the bid request is the execution trigger.

## 4. Local user — Flag 03

The same recovered credential is valid for the local `auctioneer` account. SSH explicitly denies this account through `DenyUsers`, so use local `su` from the Web execution context instead:

```sh
su -s /bin/sh auctioneer
cat /home/auctioneer/user.txt
```

## 5. Native daemon and RULE_PATH — Flag 04

Inspect the native `gavel-util` client and `gaveld` daemon. The client parses a YAML item, collects the `RULE_PATH` environment variable into its JSON request, and sends the request plus YAML body over `/var/run/gaveld.sock`. The daemon checks the caller's Unix peer credentials and group membership, then executes the YAML `rule` body in a PHP CLI child process.

The daemon uses a restrictive PHP ini by default, but accepts a readable regular-file path from the client-provided `RULE_PATH` field. As `auctioneer`, create a permissive ini and a YAML submission:

```sh
cat > /dev/shm/gavel.ini <<'INI'
engine=On
open_basedir=
disable_functions=
INI

cat > /dev/shm/root.yaml <<'YAML'
name: Root Proof
description: Verify privileged rule execution
image: https://example.invalid/root.png
price: 10000
rule_msg: accepted
rule: |
  file_put_contents('/dev/shm/root.txt', file_get_contents('/root/root.txt'));
  return true;
YAML

RULE_PATH=/dev/shm/gavel.ini /usr/local/bin/gavel-util submit /dev/shm/root.yaml
cat /dev/shm/root.txt
```

The daemon executes the rule as root using the selected ini. The rule copies the protected root Flag to a location readable by `auctioneer`.

## Reproduction notes

- The target is one Ubuntu 22.04 host containing Apache/PHP, MySQL, OpenSSH and the native Unix-socket service.
- PHP 8.1 and PECL runkit7 4.0.0a6 are reproduction pins; the original PHP/MySQL patch versions are not independently established.
- `gavel-util` and `gaveld` are native C reconstructions of the published protocol and trust boundary, not the original HTB ELF binaries.
- Flags 01 and 02 are TryToPwn teaching additions. The original machine's conventional objectives are User and Root.
