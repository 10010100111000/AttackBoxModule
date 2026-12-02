# Cronos — Author's verification notes

Not a player-facing answer page. Source: https://0xdf.gitlab.io/2020/04/14/htb-cronos.html ; https://davidhamann.de/2020/02/02/htb-writeup-cronos/

1. **Recon:** TCP 22, 53 and 80; UDP 53. IP address shows Apache default. Reverse PTR returns `ns1.cronos.test`; `dig axfr cronos.test @TARGET` produces real authoritative zone including `www`, `admin` and independent DNS TXT Flag. Addresses reflect Docker current target address.
2. **Discovery:** Add the discovered names to local hosts if not using target DNS. The `cronos.test` and `www.cronos.test` hostnames serve genuine Laravel; `admin.cronos.test` shows separate login.
3. **SQLi:** admin PHP uses original `md5(password)` with unsafe `mysqli_query` concatenation. Because the DB has one user, a classic `' or 1=1-- -` login bypass leads to Net Tool. The SQL stage Flag lives as a real DB notice, not an endpoint with hardcoded success.
4. **Command:** Net Tool supports real `ping`/`traceroute`. The original source concatenates request `command` and `host` without shell-safe argument separation and passes them to PHP `exec()`. The www-data process can execute code and read `/home/noulis/user.txt`.
5. **Root:** the system crontab runs `php /var/www/laravel/artisan schedule:run` as UID 0 every minute. The script is a **real Laravel Artisan** from Composer, but its file is owned/writable by www-data. After legitimate lower privilege access, altering its contents causes actual root cron to execute modified PHP. `/root/root.txt` is only readable by root. No fake SUID helper, Worker injection or host root.

The original VM used Ubuntu 16.04; this image uses Ubuntu 22.04 with a modern real Laravel 10 and MariaDB. Do not advertise matching ancient package revisions or claim this is a byte-identical HTB clone. The Web design is independent; application logic is based on the public original PHP source excerpts. Flag01 (DNS) and Flag02 (SQL) were added as TryToPwn study checkpoints and do not claim upstream origin.

**Validation state:** not yet confirmed by current CI. All statements about reachable Flags, size and timings must be checked on the PR's actual Actions output.
