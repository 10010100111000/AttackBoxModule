# Previse Source Lock

## Confirmed upstream observations

| Component | Evidence | Locked target line |
|---|---|---|
| OS | Original SSH login banner reports Ubuntu 18.04.5 LTS | Ubuntu 18.04 |
| Apache | Original HTTP Banner reports Apache/2.4.29 (Ubuntu) | Bionic Apache 2.4.29 package line; package revision to be verified in CI |
| OpenSSH | Original SSH banner reports OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 | 7.6p1 / 4ubuntu0.3 evidence; installed package revision to be measured |
| MySQL | Independent original-machine output reports 5.7.35-0ubuntu0.18.04.1 | Build uses the archived Bionic MySQL 5.7 package line; exact installed patch revision is recorded by CI. This is not a vulnerable component in the attack path. |
| PHP | Application source and Apache PHP execution are confirmed; no reliable original `php -v` capture located | PHP 7.2 Bionic package line used for compatibility; exact original revision is not claimed |
| Python | PHP invokes `/usr/bin/python`; original script is reported as 320 bytes | Python 2 interpreter path retained; script independently reconstructed |

## Source references

- [HTB machine page](https://www.hackthebox.com/machines/previse)
- [0xdf walkthrough](https://0xdf.gitlab.io/2022/01/08/htb-previse.html)
- [Public PHP source mirror](https://github.com/Aviksaikat/WalkThroughs/tree/main/HackTheBox/Previse/siteBackup) — behavioral cross-reference only; redistribution license not verified.
- [Independent MySQL version transcript](https://blog.daehyung.dev/hackthebox-linux/hackthebox-previse)

## Application evidence

The original backup file list is documented by multiple independent writeups. Publicly mirrored PHP source confirms the following behaviors:

- Account pages issue a redirect for unauthenticated sessions but continue executing without `exit`.
- `accounts.php` checks only whether a session username exists; it does not enforce an administrator role.
- Account hashes use PHP `crypt()` with the MD5Crypt salt `$1$🧂llol$`.
- Files are stored in the MySQL `files` table as BLOB data. Downloads are served by database ID.
- `download.php` appends access records to `/var/www/file_access.log`.
- `logs.php` concatenates the POST `delim` parameter into an `exec()` command.
- `config.php` uses the local MySQL root account for the `previse` database.
- `access_backup.sh` invokes `gzip` and `date` without absolute paths.

The public source mirror has no verified redistribution license. Its files are used only as behavioral evidence; the TryToPwn application is independently authored.

## Explicit reconstruction boundaries

- The original complete VM image and package manifest are not available.
- PHP's exact original patch revision and the exact original Python script bytes are not established.
- The original MySQL 5.7.35 version is supported by an independent session transcript. The archived Bionic repository may supply a later 5.7 maintenance package; the exact built version must be recorded and disclosed. OpenSSH retains the original 7.6p1 upstream line, while the Ubuntu package revision may be newer.
- The application pages are independently reconstructed. The original UI structure and workflows are preserved where supported by evidence; static assets are locally authored and are not represented as original binaries.
- The original public `m4lwhere` hash is `$1$🧂llol$DQpmdvnb7EeuO6UaqRItf.`; independent writeups recover `ilovecody112235!` from RockYou. The reconstruction preserves this pair so the original Unicode-salt MD5Crypt and SSH-reuse stage remains solvable. The database root password and Flags are reconstruction-specific.
- PHP mysqli connections and the test MySQL client explicitly use `utf8mb4` so the Unicode salt round-trips without mojibake. CI checks that PHP's actual `crypt()` output matches the original public hash.
- The original User and Root privilege-boundary Flags are retained. Three additional TryToPwn teaching Flags are added at real observable boundaries: the body of the protected 302 response, a deployment note inside the downloadable backup archive, and a private artifact readable by the `www-data` service identity after command execution. These are explicitly reconstruction-only training markers, not original HTB flags.
- No SQLi, XSS, upload-to-webshell, SSRF, or other unrelated vulnerability is added.
