#!/usr/bin/env bash
set -Eeuo pipefail
set -x
test -s /home/vdaisley/user.txt
test -s /root/root.txt
test -s /var/www/latex/example.png
test -s /var/www/latex/demo/fraction.png
test -s /var/www/latex/demo/greek.png
test -s /var/www/latex/demo/summ.png
test -s /var/www/latex/demo/sqrt.png
test "$(stat -c '%a %U:%G' /var/www)" = "755 root:root"
test "$(stat -c '%a %U:%G' /var/www/html)" = "775 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev)" = "755 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/html/index.html)" = "664 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex)" = "755 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex/header.tex)" = "664 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex/demo)" = "775 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex/tempfiles)" = "777 www-data:www-data"
runuser -u www-data -- test -w /var/www/html
runuser -u www-data -- test -w /var/www/dev
runuser -u www-data -- test -w /var/www/latex
runuser -u www-data -- test -w /var/www/latex/tempfiles
test "$(stat -c '%a %U:%G' /var/www/stats/files)" = "755 root:root"
test "$(stat -c '%a %U:%G' /var/www/stats/files/load.png)" = "644 root:root"
test "$(stat -c '%a %U:%G' /var/www/stats/files/network.png)" = "644 root:root"
test -s /var/www/stats/files/load.png
test ! -s /var/www/stats/files/network.png
test "$(stat -c '%a %U:%G' /home/vdaisley/user.txt)" = "640 root:vdaisley"
test "$(stat -c '%a %U:%G' /root/root.txt)" = "600 root:root"
test "$(stat -c '%a %U:%G' /opt/gnuplot)" = "733 root:root"
test "$(stat -c '%a %U:%G' /var/www/dev/index.html)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/styles.css)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/script.js)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/styles.css)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/LICENSE)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/.htaccess)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/.htpasswd)" = "644 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev/verification.txt)" = "644 root:root"
runuser -u www-data -- test -r /var/www/dev/.htpasswd
runuser -u vdaisley -- test -r /home/vdaisley/user.txt
runuser -u vdaisley -- test -w /opt/gnuplot
if runuser -u www-data -- test -r /home/vdaisley/user.txt; then echo "www-data can read User Flag" >&2; exit 1; fi
if runuser -u vdaisley -- test -r /root/root.txt; then echo "vdaisley can read Root Flag" >&2; exit 1; fi
grep -q 'ServerName topology.ttp' /etc/apache2/sites-enabled/topology.conf
grep -q 'ServerName latex.topology.ttp' /etc/apache2/sites-enabled/topology.conf
grep -q 'ServerName dev.topology.ttp' /etc/apache2/sites-enabled/topology.conf
grep -q 'ServerName stats.topology.ttp' /etc/apache2/sites-enabled/topology.conf
grep -q 'AuthName "Under construction"' /var/www/dev/.htaccess
grep -q '<Directory /var/www/stats/files>' /etc/apache2/sites-enabled/topology.conf
grep -Fq 'find "/opt/gnuplot" -name "*.plt" -exec gnuplot' /etc/cron.d/topology
grep -q 'mmin +5 -mmin -300' /etc/cron.d/topology
grep -q 'stripos($texinput, $filterstring)' /var/www/latex/equation.php
grep -q 'uniqid(rand(), true)' /var/www/latex/equation.php
grep -q 'pdflatex ' /var/www/latex/equation.php
grep -q 'convert -density 300' /var/www/latex/equation.php
if grep -q 'set -e' /opt/gnuplot/getdata.sh; then echo "getdata.sh must preserve original non-fatal grep behavior" >&2; exit 1; fi
if command -v lsattr >/dev/null 2>&1 && command -v chattr >/dev/null 2>&1; then
    attr="$(lsattr -d /opt/gnuplot/getdata.sh | awk '{print $1}')"
    if [[ "$attr" == *i* ]]; then
        echo "getdata.sh immutable attribute: PRESENT"
    else
        cap_eff="$(awk '$1 == "CapEff:" {print $2}' /proc/self/status)"
        if [[ -z "$cap_eff" ]]; then
            echo "getdata.sh immutable attribute: UNKNOWN (CapEff unavailable)"
        elif (( (16#$cap_eff & (1 << 9)) == 0 )); then
            echo "getdata.sh immutable attribute: CAPABILITY_NOT_GRANTED (CAP_LINUX_IMMUTABLE absent)"
        else
            probe="$(mktemp /tmp/topology-immutable-probe.XXXXXX)"
            probe_error="$(mktemp /tmp/topology-immutable-error.XXXXXX)"
            if chattr +i "$probe" 2>"$probe_error"; then
                chattr -i "$probe"
                rm -f "$probe" "$probe_error"
                echo "getdata.sh immutable attribute: TARGET_SETUP_MISSING (probe succeeded with CAP_LINUX_IMMUTABLE)"
                exit 1
            else
                error="$(tr '\n' ' ' < "$probe_error")"
                rm -f "$probe" "$probe_error"
                echo "getdata.sh immutable attribute: FILESYSTEM_OR_POLICY_REJECTED (${error:-no error output})"
            fi
        fi
    fi
else
    echo "getdata.sh immutable attribute: CHATTR_TOOLS_UNAVAILABLE"
fi
echo "Topology engineering boundaries: PASS"
