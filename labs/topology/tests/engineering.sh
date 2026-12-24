#!/usr/bin/env bash
set -Eeuo pipefail
set -x
test -s /home/vdaisley/user.txt
test -s /root/root.txt
test "$(dpkg-query -W -f='${Version}' openssh-server)" = "1:8.2p1-4ubuntu0.7"
test "$(dpkg-query -W -f='${Version}' openssh-client)" = "1:8.2p1-4ubuntu0.7"
echo "Topology runtime package versions:"
dpkg-query -W -f='${binary:Package}=${Version}\n' apache2 libapache2-mod-php7.4 php7.4-cli imagemagick ghostscript texlive-latex-base texlive-latex-extra texlive-fonts-recommended gnuplot-nox
printf 'apache2: %s\n' "$(apache2 -v | sed -n '1p')"
printf 'php: %s\n' "$(php -v | sed -n '1p')"
printf 'pdflatex: %s\n' "$(pdflatex --version | sed -n '1p')"
printf 'ghostscript: %s\n' "$(gs --version)"
printf 'imagemagick: %s\n' "$(convert -version | sed -n '1p')"
printf 'gnuplot: %s\n' "$(gnuplot --version)"
test "$(apache2 -v | sed -n '1p')" = "Server version: Apache/2.4.41 (Ubuntu)"
test "$(gnuplot --version)" = "gnuplot 5.2 patchlevel 8"
pdflatex_version="$(pdflatex --version | sed -n '1p')"
case "$pdflatex_version" in
    "pdfTeX 3.14159265-2.6-1.40.20 (TeX Live 2019/Debian)") ;;
    *) echo "Unexpected pdfTeX version: $pdflatex_version" >&2; exit 1 ;;
esac
pdflatex_format="$(kpsewhich --engine=pdftex pdflatex.fmt)"
printf 'pdflatex selected format: %s\\n' "$pdflatex_format"
test "$pdflatex_format" = "/var/lib/texmf/web2c/pdftex/pdflatex.fmt"
test -s "$pdflatex_format"
grep -Fq 'preloaded format=pdflatex 2022.2.15' /var/lib/texmf/web2c/pdftex/pdflatex-build.log

tex_probe="$(mktemp -d /tmp/topology-tex-version.XXXXXX)"
printf '%s\\n' '\\documentclass{article}' '\\begin{document}' 'version probe' '\\end{document}' > "$tex_probe/version.tex"
(cd "$tex_probe" && pdflatex -interaction=nonstopmode version.tex > "$tex_probe/version.stdout")
format_line="$(grep -m1 'preloaded format=pdflatex' "$tex_probe/version.stdout" || true)"
printf 'runtime pdflatex banner: %s\\n' "$format_line"
grep -Fq 'preloaded format=pdflatex)' "$tex_probe/version.stdout"

tex_probe="$(mktemp -d /tmp/topology-tex-version.XXXXXX)"
printf '%s\\n' '\\documentclass{article}' '\\begin{document}' 'version probe' '\\end{document}' > "$tex_probe/version.tex"
(cd "$tex_probe" && pdflatex -interaction=nonstopmode version.tex > "$tex_probe/version.stdout")
format_line="$(grep -m1 'preloaded format=pdflatex' "$tex_probe/version.stdout" || true)"
printf 'runtime pdflatex banner: %s\\n' "$format_line"
grep -Fq 'preloaded format=pdflatex)' "$tex_probe/version.stdout"
rm -rf "$tex_probe"
test -s /var/www/latex/example.png
test -s /var/www/latex/demo/fraction.png
test -s /var/www/latex/demo/greek.png
test -s /var/www/latex/demo/summ.png
test -s /var/www/latex/demo/sqrt.png
test "$(stat -c '%a %U:%G' /var/www)" = "755 root:root"
test "$(stat -c '%a %U:%G' /var/www/html)" = "775 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/dev)" = "755 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/html/index.html)" = "664 www-data:www-data"
test -s /var/www/html/css/w3.css
test "$(stat -c '%a %U:%G' /var/www/html/css/w3.css)" = "664 www-data:www-data"
test "$(stat -c '%s' /var/www/html/css/w3.css)" = "23427"
test ! -e /var/www/html/assets/site.css
test "$(stat -c '%a %U:%G' /var/www/html/images)" = "775 www-data:www-data"
for image in miskatonic-seal.svg lilian-klein.svg vajramani-daisley.svg derek-abrahams.svg; do
    test -s "/var/www/html/images/$image"
    test "$(stat -c '%a %U:%G' "/var/www/html/images/$image")" = "664 www-data:www-data"
done
test -s /var/www/html/css/w3.css
test "$(stat -c '%a %U:%G' /var/www/html/css/w3.css)" = "664 www-data:www-data"
test "$(stat -c '%s' /var/www/html/css/w3.css)" = "23427"
test ! -e /var/www/html/assets/site.css
test "$(stat -c '%a %U:%G' /var/www/latex)" = "755 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex/header.tex)" = "664 www-data:www-data"
test "$(stat -c '%s' /var/www/latex/header.tex)" = "502"
test "$(stat -c '%a %U:%G' /var/www/latex/demo)" = "775 www-data:www-data"
test "$(stat -c '%a %U:%G' /var/www/latex/tempfiles)" = "777 www-data:www-data"
runuser -u www-data -- test -w /var/www/html
runuser -u www-data -- test -w /var/www/dev
runuser -u www-data -- test -w /var/www/latex
runuser -u www-data -- test -w /var/www/latex/tempfiles
test "$(stat -c '%a %U:%G' /var/www/stats/files)" = "755 root:root"
test "$(stat -c '%a %U:%G' /var/www/stats/files/load.png)" = "644 root:root"
test "$(stat -c '%a %U:%G' /var/www/stats/files/network.png)" = "644 root:root"
test "$(stat -c '%s' /var/www/stats/index.html)" = "108"
test -s /var/www/stats/files/load.png
test ! -s /var/www/stats/files/network.png
test "$(stat -c '%a %U:%G' /home/vdaisley/user.txt)" = "640 root:vdaisley"
test "$(stat -c '%a %U:%G' /root/root.txt)" = "600 root:root"
gnuplot_dir_mode="$(stat -c '%a' /opt/gnuplot)"
case "$gnuplot_dir_mode" in
    733|1733) ;;
    *) echo "Unexpected /opt/gnuplot mode: $gnuplot_dir_mode" >&2; exit 1 ;;
esac
test "$(stat -c '%U:%G' /opt/gnuplot)" = "root:root"
test "$(stat -c '%a %U:%G' /opt/gnuplot/getdata.sh)" = "755 root:root"
if runuser -u vdaisley -- rm -f /opt/gnuplot/getdata.sh 2>/dev/null; then
    echo "vdaisley unexpectedly removed root getdata.sh" >&2
    exit 1
fi
test -x /opt/gnuplot/getdata.sh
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
grep -Fxq '* * * * * root /opt/gnuplot/getdata.sh' /etc/cron.d/topology
grep -Fxq '* * * * * root find "/opt/gnuplot" -name "*.plt" -exec gnuplot {} \;' /etc/cron.d/topology
grep -Fxq '*/10 * * * * root find "/opt/gnuplot" -name "*.plt" -mmin +5 -mmin -300 -exec /usr/bin/rm -rf {} \;' /etc/cron.d/topology

# Exercise the original cleanup window in isolation. Do not let the test delete
# the stock plot scripts that the rest of this test suite still needs.
cleanup_dir="$(mktemp -d /tmp/topology-cleanup-test.XXXXXX)"
cleanup_expired="$cleanup_dir/ttp-cleanup-expired.plt"
cleanup_fresh="$cleanup_dir/ttp-cleanup-fresh.plt"
cleanup_ancient="$cleanup_dir/ttp-cleanup-ancient.plt"
cleanup() { rm -rf "$cleanup_dir"; }
trap cleanup EXIT
printf '# cleanup boundary test\n' > "$cleanup_expired"
printf '# cleanup boundary test\n' > "$cleanup_fresh"
printf '# cleanup boundary test\n' > "$cleanup_ancient"
touch -d '10 minutes ago' "$cleanup_expired"
touch -d '2 minutes ago' "$cleanup_fresh"
touch -d '310 minutes ago' "$cleanup_ancient"
find "$cleanup_dir" -name "*.plt" -mmin +5 -mmin -300 -exec /usr/bin/rm -rf {} \;
test ! -e "$cleanup_expired"
test -e "$cleanup_fresh"
test -e "$cleanup_ancient"
cleanup
trap - EXIT

# The original stock plot scripts predate the five-hour cleanup window.
test -f /opt/gnuplot/loadplot.plt
test -f /opt/gnuplot/networkplot.plt
find /opt/gnuplot/loadplot.plt -mmin +300 >/dev/null
find /opt/gnuplot/networkplot.plt -mmin +300 >/dev/null
grep -q 'stripos($texinput, $filterstring)' /var/www/latex/equation.php
grep -q 'uniqid(rand(), true)' /var/www/latex/equation.php
grep -q 'pdflatex ' /var/www/latex/equation.php
grep -q 'convert -density 300' /var/www/latex/equation.php
grep -Fq "netstat -i | grep enp | tr -s ' ' | cut -d ' ' -f3,7 >> /opt/gnuplot/netdata.dat" /opt/gnuplot/getdata.sh
grep -Fq "plot '/opt/gnuplot/loaddata.dat'" /opt/gnuplot/loadplot.plt
grep -Fq "plot '/var/www/gnuplot/netdata.dat'" /opt/gnuplot/networkplot.plt
expected_netdata="$(cat <<'EOF'
15877 27855
16248 28281
16284 28365
16653 28610
17011 28978
17454 29478
17787 29725
17997 29903
18330 30138
18784 30431
EOF
)"
expected_loaddata="$(cat <<'EOF'
0.08
0.06
0.03
0.02
0.05
0.11
0.07
0.04
0.02
0.01
EOF
)"
test "$(head -n 10 /opt/gnuplot/netdata.dat)" = "$expected_netdata"
test "$(head -n 10 /opt/gnuplot/loaddata.dat)" = "$expected_loaddata"
if grep -q 'set -e' /opt/gnuplot/getdata.sh; then echo "getdata.sh must preserve original non-fatal grep behavior" >&2; exit 1; fi
if command -v lsattr >/dev/null 2>&1; then
    attr="$(lsattr -d /opt/gnuplot/getdata.sh | awk '{print $1}')"
else
    attr=""
fi
if [[ "$attr" == *i* ]]; then
    test "$gnuplot_dir_mode" = "733"
    echo "getdata.sh protection: IMMUTABLE_ATTRIBUTE"
else
    test "$gnuplot_dir_mode" = "1733"
    echo "getdata.sh protection: STICKY_DIRECTORY_FALLBACK"
fi
if runuser -u vdaisley -- rm -f /opt/gnuplot/getdata.sh 2>/dev/null; then
    echo "getdata.sh is removable by vdaisley" >&2
    exit 1
fi
test -f /opt/gnuplot/getdata.sh
echo "Topology engineering boundaries: PASS"
