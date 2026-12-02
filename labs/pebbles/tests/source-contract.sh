#!/usr/bin/env bash
set -euo pipefail
test "$(dpkg-query -W -f='${Version}' zoneminder)" = '1.29.0+dfsg-1ubuntu2'
test -f /usr/share/zoneminder/www/ajax/log.php
grep -Fq '$limit = isset($_POST[' /usr/share/zoneminder/www/ajax/log.php
grep -Fq '$sql .= " order by ".$sortField." ".$sortOrder." limit ".$limit;' /usr/share/zoneminder/www/ajax/log.php
test -f /usr/share/zoneminder/www/index.php
dpkg-query -W -f='${Version}' mysql-server-5.7 | grep -Eq '^5[.]7[.]'
# The original machine inherited the /zm Alias across both Apache listeners.
grep -Eq '^[[:space:]]*Alias[[:space:]]+/zm[[:space:]]' /etc/apache2/conf-enabled/zoneminder.conf
echo 'PASS: authentic ZoneMinder 1.29.0 package and vulnerable source'

# Independent original scans show Apache on 8080, a Tomcat homepage and /zm.
grep -qF 'Listen 8080' /etc/apache2/sites-enabled/pebbles.conf
grep -qF 'ProxyPass "/zm" "!"' /etc/apache2/sites-enabled/pebbles.conf
grep -qF 'port="18080" address="127.0.0.1" protocol="HTTP/1.1"' /opt/tomcat/conf/server.xml
apache2ctl configtest >/dev/null
tomcat_page=$(curl -fsS --max-time 7 http://127.0.0.1:8080/)
[[ "$tomcat_page" == *Tomcat* ]]
zm_8080=$(curl -fsS --max-time 7 http://127.0.0.1:8080/zm/index.php)
[[ "$zm_8080" == *ZoneMinder* ]]
echo 'PASS: Apache 8080 proxies genuine Tomcat and serves genuine ZoneMinder'
