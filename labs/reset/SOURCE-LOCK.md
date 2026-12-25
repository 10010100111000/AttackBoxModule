# Reset source lock

## Evidence
- 0xdf HTB Reset / Beyond Root: https://0xdf.gitlab.io/2025/07/15/htb-reset.html
- tr3m0x published reset_password.php and file sizes: https://tr3m0x.github.io/blog/writeups/htb/reset/
- TheCyberSimon original VulnLab Reset: https://blog.thecybersimon.com/posts/Reset-VL/
- mcz3n independent dashboard source excerpt: https://mcz3n.com/blog/htb-reset

## Confirmed HTB behavior
Ubuntu 22.04 family, Apache 2.4.52, PHP, SQLite, OpenSSH 8.9p1 and netkit R-services. Ports 22, 80, 512 (rexec), 513 (rlogin), 514 (rsh). Original webroot sizes: index.php 4974 bytes, dashboard.php 2795 bytes, reset_password.php 1154 bytes, db.sqlite 16384 bytes. SQLite users schema: id, username, password_hash, is_admin. Password reset uses bin2hex(random_bytes(4)), stores sha1(), returns plaintext password and timestamp. Browser renders timestamp only. Dashboard validates realpath against /var/log then includes readable files. Apache combined access log allows log poisoning. www-data belongs to adm and can read /home/sadm/user.txt. /etc/hosts.equiv denies root/local and trusts sadm. sadm has tmux session sadm_session. sudo allows nano /etc/firewall.sh and tail on syslog/auth.log. Root flag path: /root/root_279e22f8.txt.

## VulnLab vs HTB
The earlier VulnLab walkthrough showed its User Flag at /flag.txt. HTB migration uses /home/sadm/user.txt. This reconstruction follows HTB paths and does not mix the older flag layout.

## Reconstructed portions
reset_password.php follows the published source listing (1154 bytes). dashboard.php's vulnerable session/path/readability/output-buffer/include block follows 0xdf and mcz3n. index.php and remaining HTML/CSS are reconstructed from observed response, screenshots, form names and AJAX behavior. SQLite schema is recreated from the published dump; original binary DB not found. Container startup, Supervisor, PAM and inetd are packaging to run the services in one container. Kernel is shared with the container host.

## Teaching extension
The original HTB machine has User and Root flags. The Web Flag is an additional authenticated dashboard maintenance reference for TryToPwn stage validation, not an original HTB feature.
