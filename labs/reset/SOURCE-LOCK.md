# Reset source lock

## Evidence
- 0xdf HTB Reset / Beyond Root: https://0xdf.gitlab.io/2025/07/15/htb-reset.html
- tr3m0x HTB Reset; includes the complete reset_password.php listing, file sizes, .rhosts contents and rlogin/tmux path: https://tr3m0x.github.io/blog/writeups/htb/reset/
- TheCyberSimon original VulnLab Reset: https://blog.thecybersimon.com/posts/Reset-VL/
- mcz3n independent dashboard source excerpt: https://mcz3n.com/blog/htb-reset

## Confirmed HTB behavior
Ubuntu 22.04.5 family, Apache 2.4.52, PHP, SQLite 3.37.2, OpenSSH 8.9p1 and netkit R-services. Ports 22, 80, 512 (rexec), 513 (rlogin), 514 (rsh). Original webroot sizes: index.php 4974 bytes, dashboard.php 2795 bytes, reset_password.php 1154 bytes, db.sqlite 16384 bytes. The private directory is root:root mode 0757 and the SQLite file is root:root mode 0666. SQLite users schema: id, username, password_hash, is_admin.
The published reset_password.php listing uses SQLite3, returns a generated 8-hex-character password, stores sha1() of it, and returns username/new_password/timestamp as JSON. The browser renders the timestamp but not new_password.
dashboard.php requires an admin session, validates realpath($file) against the /var/log prefix, checks readability, then includes the file inside an output buffer and splits the output into log lines. Apache combined access.log records request headers, enabling PHP log poisoning.
www-data belongs to adm and can read /home/sadm/user.txt. /etc/hosts.equiv contains denials for root and local followed by + sadm. /home/sadm/.rhosts is exactly seven bytes and contains "+ sadm\n", allowing passwordless rlogin as sadm from a matching local account. The detached tmux session is named sadm_session; its scrollback contains the original `echo <password> | sudo -S nano /etc/firewall.sh` command. As documented by 0xdf and tr3m0x, piping the password to Nano causes `Too many errors from stdin` and Nano exits; this is expected behavior and leaves the password in the tmux shell history. The attacker extracts that password, then runs `sudo /usr/bin/nano /etc/firewall.sh` from the interactive rlogin terminal. The sudo policy uses `timestamp_timeout=-1`, `use_pty`, and `!syslog`, and allows Nano plus tail on syslog/auth.log. Inside Nano, press `Ctrl+R` to open Read File, then `Ctrl+X` from that prompt to open Execute Command. 0xdf's writeup uses `reset; bash 1>&0 2>&0`; tr3m0x documents `reset; sh 1>&0 2>&0`. The E2E currently follows 0xdf's Bash variant. The terminal display may remain visually corrupted after the escape; that does not mean the shell failed. Root flag path: /root/root_279e22f8.txt.

## Variant and source-conflict notes
The original VulnLab walkthrough and the retired HTB machine share the broad web-to-rlogin-to-tmux-to-sudo-nano chain, but their Flag locations differ. The earlier VulnLab walkthrough showed its User Flag at /flag.txt; HTB uses /home/sadm/user.txt and /root/root_279e22f8.txt. This reconstruction follows HTB paths.
Some CWES-preparation notes describe extracting the sadm password from /var/log/audit/audit.log.1. Other direct HTB reproductions document the original .rhosts/rlogin route and the same tmux command. The baseline here follows the directly demonstrated rlogin route and does not add auditd or an audit-log credential side path without evidence that it belongs to the original target image.

## Reconstructed portions
reset_password.php follows the complete published PHP source listing. dashboard.php's vulnerable session/path/readability/output-buffer/include block follows 0xdf and mcz3n. The remaining dashboard presentation and index.php are reconstructed from the observed response, screenshots, form names and AJAX behavior; their complete original source files were not located. The SQLite schema is recreated from the published dump; the original binary database was not found. Container startup, Supervisor, PAM and inetd wiring are packaging to run the documented services in one Docker target. The container shares the host kernel.

## Teaching extension
The original HTB machine has User and Root flags. The Web Flag is an additional authenticated dashboard maintenance reference for TryToPwn stage validation, not an original HTB feature.
