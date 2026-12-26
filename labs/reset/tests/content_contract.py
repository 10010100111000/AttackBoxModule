#!/usr/bin/env python3
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
APP = LAB / "app"
reset = (APP / "reset_password.php").read_text(encoding="utf-8")
dashboard = (APP / "dashboard.php").read_text(encoding="utf-8")
index = (APP / "index.php").read_text(encoding="utf-8")
frontend = (APP / "assets/app.js").read_text(encoding="utf-8")
inetd = (LAB / "config/inetd.conf").read_text(encoding="utf-8")
trust = (LAB / "config/hosts.equiv").read_text(encoding="utf-8")
sudoers = (LAB / "config/sudoers-reset-sadm").read_text(encoding="utf-8")
setup = (LAB / "scripts/build-setup.sh").read_text(encoding="utf-8")
entrypoint = (LAB / "scripts/entrypoint.sh").read_text(encoding="utf-8")
dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8") + (LAB / "Dockerfile.base").read_text(encoding="utf-8")
apt_lock = (LAB / "apt-packages.lock").read_text(encoding="utf-8")
attacker_dockerfile = (LAB / "tests/attacker.Dockerfile").read_text(encoding="utf-8")
attacker_apt_lock = (LAB / "tests/attacker-packages.lock").read_text(encoding="utf-8")
chain = (LAB / "tests/full_chain.py").read_text(encoding="utf-8")
REPO = LAB.parents[1]
machine_challenge = (REPO / "challenges/reset/Reset.md").read_text(encoding="utf-8")
web_challenge = (REPO / "challenges/reset-web/Admin Login.md").read_text(encoding="utf-8")

# The shared publisher must recognize exactly one Reset target. It must not be
# marked published until GHCR supplies a real image digest and release tag.
catalog = json.loads((REPO / "catalog/lab-images.json").read_text(encoding="utf-8"))
reset_entries = [item for item in catalog["images"] if item.get("slug") == "reset"]
assert len(reset_entries) == 1
reset_entry = reset_entries[0]
assert reset_entry["path"] == "labs/reset"
assert reset_entry["dockerfile"] == "labs/reset/Dockerfile"
assert reset_entry["status"] in ("unpublished", "versioned")
if reset_entry["status"] == "unpublished":
    assert reset_entry["published_image"] is None
    assert reset_entry["published_image_digest"] is None
    assert reset_entry["published_image_version"] is None
else:
    assert reset_entry["published_image_version"]
    assert reset_entry["published_image_digest"]

assert len(reset.encode("utf-8")) == 1154, "published reset_password.php source length changed"
assert "new SQLite3('private_34eee5d2/db.sqlite')" in reset
assert "bin2hex(random_bytes(4))" in reset
assert "sha1($newPassword)" in reset
assert "'new_password' => $newPassword" in reset
assert "'timestamp' => date('Y-m-d H:i:s')" in reset

assert "define('ALLOWED_BASE_DIR', '/var/log')" in dashboard
assert "realpath($filePath)" in dashboard
assert "strpos($realPath, ALLOWED_BASE_DIR) === 0" in dashboard
assert "is_readable($file)" in dashboard
assert "ob_start();" in dashboard and "include($file);" in dashboard
assert 'explode("\\n", ob_get_clean())' in dashboard

assert "sha1($password)" in index
assert "$_SESSION['admin']" in index
assert "resetPasswordForm" in index and "reset_password.php" in frontend
assert "data.timestamp" in frontend
assert "data.new_password" not in frontend

for service in ("in.rexecd", "in.rlogind", "in.rshd"):
    assert service in inetd
assert "- root" in trust and "- local" in trust and "+ sadm" in trust
assert "printf '+ sadm\\n' > /home/sadm/.rhosts" in setup
assert "pam_rhosts.so" in (LAB / "config/pam-rlogin").read_text(encoding="utf-8")

for command in (
    "/usr/bin/nano /etc/firewall.sh",
    "/usr/bin/tail /var/log/syslog",
    "/usr/bin/tail /var/log/auth.log"
):
    assert command in sudoers

assert "rm -f /var/www/html/index.html" in setup
assert "useradd --uid 1000" in setup and "useradd --uid 1001" in setup
assert "usermod -a -G adm www-data" in setup
assert 'getent services "$name"' in setup
assert "getent services exec" in setup
assert "getent services login" in setup
assert "getent services shell" in setup
assert "chmod 0757 /var/www/html/private_34eee5d2" in setup
assert "chmod 0700 /opt/reset/seed" in setup
assert "chmod 0400 /opt/reset/seed/*.txt" in setup
assert "chown root:adm /var/log/apache2/access.log /var/log/apache2/error.log" in setup
assert "chown syslog:adm /var/log/syslog /var/log/auth.log" in setup
assert 'chown syslog:adm "$log"' in entrypoint
assert "tmux new-session -d -s sadm_session" in entrypoint
assert "echo $SADM_PASSWORD | sudo -S nano /etc/firewall.sh" in entrypoint
assert "sudo -S -p '' -v" not in entrypoint
assert "Defaults:sadm timestamp_timeout=-1, mail_badpass, use_pty, !syslog" in sudoers
assert "ssh-keygen -A" not in setup and "ssh-keygen -A" not in entrypoint
assert "for key_type in rsa ed25519" in entrypoint
assert "ssh-keygen -q -t rsa -b 3072" in entrypoint
assert "ssh-keygen -q -t ed25519" in entrypoint
assert "sshd -t -f /etc/ssh/sshd_config" in entrypoint
assert "rm -f /etc/ssh/ssh_host_*" in dockerfile
assert "sudo -S -l" not in entrypoint
assert "EXPOSE 22 80 512 513 514" in dockerfile
assert "jammy main restricted universe multiverse" in dockerfile
assert "jammy-updates main restricted universe multiverse" in dockerfile
assert "reset.ttp" in (LAB / "config/000-default.conf").read_text(encoding="utf-8")
assert "rsh-redone-client=85-3" in attacker_apt_lock

# Reproducible Ubuntu base, repository snapshot and explicit package versions.
base_ref = "ubuntu:jammy-20261214.1@sha256:a0b716734eb8e9685ff19798fd8a66c14d38b58ecc58a297e15adf5e10af012d"
snapshot = "20261225T093200Z"
assert base_ref in dockerfile and base_ref in attacker_dockerfile
assert f"ARG UBUNTU_SNAPSHOT={snapshot}" in dockerfile
assert f"ARG UBUNTU_SNAPSHOT={snapshot}" in attacker_dockerfile
assert "[snapshot=%s]" in dockerfile and "[snapshot=%s]" in attacker_dockerfile
assert "multiverse\\n" in dockerfile and "multiverse\\n" in attacker_dockerfile
assert dockerfile.index("policy-rc.d") < dockerfile.index("apt-get install")
assert "dpkg --compare-versions" in dockerfile and "ge 2.4.11" in dockerfile
assert "apt-get update -o Acquire::https::Verify-Peer=false" in dockerfile
assert "apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=20261130ubuntu0.22.04.1" in dockerfile
assert "apt-get update -o Acquire::https::Verify-Peer=false" in attacker_dockerfile
assert "apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=20261130ubuntu0.22.04.1" in attacker_dockerfile
assert "xargs -r apt-get install -y --no-install-recommends" in dockerfile
assert "xargs -r apt-get install -y --no-install-recommends" in attacker_dockerfile
assert dockerfile.index("apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=") < dockerfile.index("xargs -r apt-get install")
assert attacker_dockerfile.index("apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=") < attacker_dockerfile.index("xargs -r apt-get install")
assert all("=" in line for line in apt_lock.splitlines())
assert all("=" in line for line in attacker_apt_lock.splitlines())
for package in (
    "apache2=2.4.52-1ubuntu4.29",
    "openssh-server=1:8.9p1-3ubuntu0.18",
    "nano=6.2-1ubuntu0.3",
    "tmux=3.2a-4ubuntu0.4",
    "sqlite3=3.37.2-2ubuntu0.10",
    "php-cli=2:8.1+92ubuntu1",
):
    assert package in apt_lock
for package in (
    "python3=3.10.6-1~22.04.1",
    "python3-pexpect=4.8.0-2ubuntu1",
    "rsh-redone-client=85-3",
):
    assert package in attacker_apt_lock

# Keep the challenge entries aligned with the single Reset lab.
assert "lab: reset" in machine_challenge and "lab: reset" in web_challenge
assert "Credential Disclosure" in web_challenge
assert "Authentication Bypass" not in web_challenge
assert "<靶机 IP> reset.ttp" in web_challenge
assert "Log Poisoning" in machine_challenge and "R-Services" in machine_challenge

# Keep the E2E privilege-escalation test aligned with the documented Nano path.
assert "shell_ready" not in chain, "do not infer shell success from tmux pane process names"
assert 'tmux send-keys -t sadm_session C-t' not in chain
assert 'tmux send-keys -t sadm_session C-r' in chain
assert 'tmux send-keys -t sadm_session C-x' in chain
assert 'tmux_send("reset; bash 1>&0 2>&0")' in chain
assert chain.count("root_probe = (") == 1
assert chain.count("tmux_send(root_probe)") == 1
nano_pos = chain.index('tmux_send("sudo /usr/bin/nano /etc/firewall.sh")')
read_pos = chain.index('tmux send-keys -t sadm_session C-r')
execute_pos = chain.index('tmux send-keys -t sadm_session C-x')
shell_pos = chain.index('tmux_send("reset; bash 1>&0 2>&0")')
probe_pos = chain.index("root_probe = (")
send_probe_pos = chain.index("tmux_send(root_probe)")
assert nano_pos < read_pos < execute_pos < shell_pos < probe_pos < send_probe_pos
assert "__RESET_ROOT_UID__0" in chain and 'FLAGS["root"] in pane' in chain

print("PASS: Reset source contract, exact reset endpoint listing, web entry, R-services, trust files, tmux and sudo path.")
