#!/usr/bin/env python3
from pathlib import Path
L=Path(__file__).resolve().parents[1]; A=L/"app"
r=(A/"reset_password.php").read_text(); d=(A/"dashboard.php").read_text(); i=(A/"index.php").read_text()
js=(A/"assets/app.js").read_text(); inetd=(L/"config/inetd.conf").read_text()
trust=(L/"config/hosts.equiv").read_text(); sudo=(L/"config/sudoers-reset-sadm").read_text()
assert "bin2hex(random_bytes(4))" in r and "sha1($newPassword)" in r and "'new_password'" in r
assert "ALLOWED_BASE_DIR" in d and "realpath($filePath)" in d and "include($file)" in d
assert "ob_start()" in d and 'explode("\\n", ob_get_clean())' in d
assert "sha1($password)" in i and "resetPasswordForm" in i and "reset_password.php" in js
assert "data.timestamp" in js and "data.new_password" not in js
for s in ("in.rexecd","in.rlogind","in.rshd"): assert s in inetd
assert "- root" in trust and "- local" in trust and "+ sadm" in trust
for s in ("/usr/bin/nano /etc/firewall.sh","/usr/bin/tail /var/log/syslog","/usr/bin/tail /var/log/auth.log"): assert s in sudo
assert "tmux new-session -d -s sadm_session" in (L/"scripts/entrypoint.sh").read_text()
assert "EXPOSE 22 80 512 513 514" in (L/"Dockerfile").read_text()
print("PASS: Reset source/configuration contract.")
