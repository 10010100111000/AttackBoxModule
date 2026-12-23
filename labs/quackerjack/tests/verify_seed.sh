#!/bin/bash
set -euo pipefail

db_count() {
    mysql -uroot rconfig -Nse "$1"
}

test "$(db_count "SELECT COUNT(*) FROM users WHERE username='admin' AND password='dc40b85276a1f4d7cb35f154236aa1b2'")" = "1"
test "$(db_count "SELECT COUNT(*) FROM settings")" = "1"
test "$(db_count "SELECT COUNT(*) FROM categories")" = "5"
test "$(db_count "SELECT COUNT(*) FROM configcommands")" = "5"
test "$(db_count "SELECT COUNT(*) FROM vendors")" = "1"
test "$(db_count "SELECT COUNT(*) FROM templates")" = "4"
test -s /home/rconfig/templates/base/base_template.yml
test -s /home/rconfig/templates/ios-telnet-noenable.yml
test -s /home/rconfig/templates/ios-telnet-enable.yml
test -s /home/rconfig/templates/ios-ssh-noenable.yml
test -s /home/rconfig/templates/ios-ssh-enable.yml
test "$(db_count "SELECT COUNT(*) FROM nodes")" = "0"
# CVE-2020-10879's published nodeId payload reaches the shell's OR branch
# because the original Quackerjack target has no Router config directory.
test "$(db_count "SELECT categoryName FROM categories WHERE id=2")" = "Routers"
if /usr/bin/find /home/rconfig/data/Routers/ -maxdepth 10 -type f >/dev/null 2>&1; then
    echo "The empty Router category unexpectedly has a filesystem directory; re-check the published nodeId exploit precondition." >&2
    exit 1
fi
test ! -e /home/rconfig/data/Routers
test "$(db_count "SELECT COUNT(*) FROM snippets WHERE snippetName='Legacy interface maintenance'")" = "1"
test "$(db_count "SELECT COUNT(*) FROM snippets WHERE snippetName='Legacy interface maintenance' AND snippet LIKE '%TTP{quackerjack_snippet_exposure_5c1a8d}%'")" = "1"
test "$(db_count "SELECT timeZone FROM settings WHERE id=1")" = "UTC"
test -f /home/rconfig/www/lib/ajaxHandlers/publicIp.txt
test "$(stat -c '%U' /home/rconfig/www/lib/ajaxHandlers/publicIp.txt)" = "apache"

# The PHP runtime must retain the original shell-execution primitive.
php -r 'if (!function_exists("exec")) { fwrite(STDERR, "PHP exec() is unavailable.\\n"); exit(1); }'
php -r '$disabled = array_filter(array_map("trim", explode(",", ini_get("disable_functions")))); if (in_array("exec", $disabled, true)) { fwrite(STDERR, "PHP exec() is disabled.\\n"); exit(1); }'
test -u /usr/bin/find
test -x /usr/bin/sudo
test -x /usr/bin/zip
sudo_output="$(sudo -l -U apache 2>&1 || true)"
if printf '%s\n' "$sudo_output" | grep -q 'NOPASSWD'; then
    echo "Apache unexpectedly has a NOPASSWD sudo grant." >&2
    exit 1
fi
test "$(stat -c '%a' /usr/bin/find)" = "4755"
test -d /home/rconfig/templates
test "$(stat -c '%U' /home/rconfig/templates)" = "apache"
test -d /home/rconfig/reports
test -f /home/rconfig/local.txt
test "$(stat -c '%a' /home/rconfig/local.txt)" = "644"
test -f /root/proof.txt
test "$(stat -c '%a' /root/proof.txt)" = "600"
test "$(stat -c '%a' /opt/quackerjack/flags)" = "700"
test "$(stat -c '%a' /opt/quackerjack/flags/manifest.json)" = "600"

if mysql -h127.0.0.1 -urconfig -p'rConfig!2026' -e 'SELECT 1' >/dev/null 2>&1; then
    echo "The application database account unexpectedly accepts TCP authentication." >&2
    exit 1
fi

echo "PASS: original seed shape, teaching record, local flags, SUID mode, and DB network boundary"
