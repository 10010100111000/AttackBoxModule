#!/bin/sh
set -eu

base=http://127.0.0.1
echo "CHECK root landing response"
curl -fsS "$base/" | grep -q "/racers/"
echo "CHECK Grav application"
curl -fsS "$base/racers/" >/dev/null
grep -q "define('GRAV_VERSION', '1.7.43')" /var/www/html/racers/system/defines.php
echo "CHECK Grav admin login route"
curl -fsS "$base/racers/admin/login" | grep -qi "password"
echo "CHECK phpSysInfo requires authentication"
code=$(curl -sS -o /dev/null -w '%{http_code}' "$base/phpsysinfo/")
test "$code" = 401
echo "CHECK phpSysInfo restricted process-list permission"
grep -Fq 'SUDO_COMMANDS="ps"' /var/www/html/sysinfo/phpsysinfo.ini
grep -Fq 'www-data ALL=(root) NOPASSWD: /usr/bin/ps' /etc/sudoers.d/phpsysinfo-ps
/usr/bin/sudo -u www-data /usr/bin/sudo -n /usr/bin/ps -axo pid,ppid,pmem,pcpu,args >/dev/null
echo "CHECK real PS process list exposes active backup credentials"
/usr/local/bin/secure-cron-runner.sh >/tmp/race-backup-e2e.log 2>&1 &
runner_pid=$!
cleanup_process_probe() {
    pkill -f "^/usr/bin/curl .*offsite-backup.race.vl" 2>/dev/null || true
    kill "$runner_pid" 2>/dev/null || true
}
trap cleanup_process_probe EXIT
found=0
for attempt in $(seq 1 15); do
    # phpSysInfo renders the process tree from its XML endpoint; the landing
    # HTML is only the UI shell and does not contain the live process data.
    curl -fsS -u admin:admin "$base/phpsysinfo/xml.php?plugin=complete" -o /tmp/race-ps-active.xml
    if grep -Fq "Wedobackupswithsecur3password5.Noonecanhackus!" /tmp/race-ps-active.xml; then
        found=1
        break
    fi
    sleep 1
done
grep -qi "phpSysInfo" /tmp/race-ps-active.xml
if [ "$found" != 1 ]; then
    echo "DEBUG curl process count: $(pgrep -xc curl || true)"
    if kill -0 "$runner_pid" 2>/dev/null; then
        echo "DEBUG secure runner is still active"
    else
        echo "DEBUG secure runner has exited"
    fi
    exit 1
fi
cleanup_process_probe
trap - EXIT
echo "CHECK actual process-tree plugin enabled"
grep -Eq '^PLUGINS="PS"$' /var/www/html/sysinfo/phpsysinfo.ini
echo "CHECK Grav backup account password"
php8.1 -r '$y=file_get_contents("/var/www/html/racers/user/accounts/backup.yaml"); preg_match("/^hashed_password:\s*[\x27\x22]?([^\x27\x22\s]+)/m", $y, $m); if (!isset($m[1]) || !password_verify("Wedobackupswithsecur3password5.Noonecanhackus!", $m[1])) exit(1);'
echo "CHECK user account ACLs"
grep -A4 '^access:' /var/www/html/racers/user/accounts/backup.yaml | grep -q 'maintenance: true'
grep -q 'pages: true' /var/www/html/racers/user/accounts/patrick.yaml
echo "CHECK Linux max identity and group"
test "$(id -nG max)" = "max racers"
! id patrick >/dev/null 2>&1
echo "CHECK User and Root Flag paths"
test -s /home/max/user.txt
test -s /root/root.txt
test "$(stat -c '%U:%G:%a' /home/max/user.txt)" = "root:max:640"
test "$(stat -c '%U:%G:%a' /root/root.txt)" = "root:root:600"
echo "CHECK authentic backup script hash"
test "$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)" = "d15804b944b40ca8540d37ed6bd80906"
echo "CHECK TOCTOU directory permissions"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts)" = "root:racers:2775"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts/backup)" = "root:racers:2755"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts/offsite-backup.sh)" = "root:root:755"
echo "CHECK secure cron runner and cron schedule"
test -x /usr/local/bin/secure-cron-runner.sh
grep -q 'secure-cron-runner.sh' /etc/cron.d/race-backup
pgrep -x cron >/dev/null
echo "CHECK SSH listener and max login"
bash -c 'echo > /dev/tcp/127.0.0.1/22'
ssh-keygen -q -t ed25519 -N "" -f /tmp/race-e2e-key
install -d -o max -g max -m 0700 /home/max/.ssh
install -o max -g max -m 0600 /tmp/race-e2e-key.pub /home/max/.ssh/authorized_keys
ssh -i /tmp/race-e2e-key -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null max@127.0.0.1 'id -un' | grep -qx max
rm -rf /home/max/.ssh /tmp/race-e2e-key /tmp/race-e2e-key.pub
echo "PASS: Race base runtime, Grav accounts, phpSysInfo, cron layout, SSH and flag permissions"
 /var/www/html/sysinfo/phpsysinfo.ini
grep -Fq 'www-data ALL=(root) NOPASSWD: /usr/bin/ps' /etc/sudoers.d/phpsysinfo-ps
/usr/bin/sudo -u www-data /usr/bin/sudo -n /usr/bin/ps -axo pid,ppid,pmem,pcpu,args >/dev/null
echo "CHECK real PS process list exposes active backup credentials"
/usr/local/bin/secure-cron-runner.sh >/tmp/race-backup-e2e.log 2>&1 &
runner_pid=$!
cleanup_process_probe() {
    pkill -f "^/usr/bin/curl .*offsite-backup.race.vl" 2>/dev/null || true
    kill "$runner_pid" 2>/dev/null || true
}
trap cleanup_process_probe EXIT
found=0
for attempt in $(seq 1 15); do
    # phpSysInfo renders the process tree from its XML endpoint; the landing
    # HTML is only the UI shell and does not contain the live process data.
    curl -fsS -u admin:admin "$base/phpsysinfo/xml.php?plugin=complete" -o /tmp/race-ps-active.xml
    if grep -Fq "Wedobackupswithsecur3password5.Noonecanhackus!" /tmp/race-ps-active.xml; then
        found=1
        break
    fi
    sleep 1
done
grep -qi "phpSysInfo" /tmp/race-ps-active.xml
if [ "$found" != 1 ]; then
    echo "DEBUG curl process count: $(pgrep -xc curl || true)"
    if kill -0 "$runner_pid" 2>/dev/null; then
        echo "DEBUG secure runner is still active"
    else
        echo "DEBUG secure runner has exited"
    fi
    exit 1
fi
cleanup_process_probe
trap - EXIT
echo "CHECK actual process-tree plugin enabled"
grep -Eq '^PLUGINS="PS"$' /var/www/html/sysinfo/phpsysinfo.ini
echo "CHECK Grav backup account password"
php8.1 -r '$y=file_get_contents("/var/www/html/racers/user/accounts/backup.yaml"); preg_match("/^hashed_password:\s*[\x27\x22]?([^\x27\x22\s]+)/m", $y, $m); if (!isset($m[1]) || !password_verify("Wedobackupswithsecur3password5.Noonecanhackus!", $m[1])) exit(1);'
echo "CHECK user account ACLs"
grep -A4 '^access:' /var/www/html/racers/user/accounts/backup.yaml | grep -q 'maintenance: true'
grep -q 'pages: true' /var/www/html/racers/user/accounts/patrick.yaml
echo "CHECK Linux max identity and group"
test "$(id -nG max)" = "max racers"
! id patrick >/dev/null 2>&1
echo "CHECK User and Root Flag paths"
test -s /home/max/user.txt
test -s /root/root.txt
test "$(stat -c '%U:%G:%a' /home/max/user.txt)" = "root:max:640"
test "$(stat -c '%U:%G:%a' /root/root.txt)" = "root:root:600"
echo "CHECK authentic backup script hash"
test "$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)" = "d15804b944b40ca8540d37ed6bd80906"
echo "CHECK TOCTOU directory permissions"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts)" = "root:racers:2775"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts/backup)" = "root:racers:2755"
test "$(stat -c '%U:%G:%a' /usr/local/share/race-scripts/offsite-backup.sh)" = "root:root:755"
echo "CHECK secure cron runner and cron schedule"
test -x /usr/local/bin/secure-cron-runner.sh
grep -q 'secure-cron-runner.sh' /etc/cron.d/race-backup
pgrep -x cron >/dev/null
echo "CHECK SSH listener and max login"
bash -c 'echo > /dev/tcp/127.0.0.1/22'
ssh-keygen -q -t ed25519 -N "" -f /tmp/race-e2e-key
install -d -o max -g max -m 0700 /home/max/.ssh
install -o max -g max -m 0600 /tmp/race-e2e-key.pub /home/max/.ssh/authorized_keys
ssh -i /tmp/race-e2e-key -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null max@127.0.0.1 'id -un' | grep -qx max
rm -rf /home/max/.ssh /tmp/race-e2e-key /tmp/race-e2e-key.pub
echo "PASS: Race base runtime, Grav accounts, phpSysInfo, cron layout, SSH and flag permissions"
