#!/bin/sh
set -eu
php -r 'exit(PHP_VERSION_ID === 70433 ? 0 : 1);'
php -r 'require "/var/www/html/vendor/autoload.php"; exit(\Twig\Environment::VERSION === "2.16.7" ? 0 : 1);'
curl --fail --silent --show-error --max-time 3 http://127.0.0.1/health.php | grep -qx 'ok'
curl --fail --silent --show-error --max-time 3 http://127.0.0.1:8081/health.php | grep -qx 'ok'
test -d /var/lib/web-injection-lab
test -x /usr/bin/convert
