#!/bin/sh
set -eu
php -r 'exit(PHP_VERSION_ID === 70433 ? 0 : 1);'
php -r 'require "/var/www/html/vendor/autoload.php"; exit(\Twig\Environment::VERSION === "2.16.7" ? 0 : 1);'
curl --fail --silent --show-error --max-time 3 http://127.0.0.1/health.php | grep -qx 'ok'
curl --fail --silent --show-error --max-time 3 http://127.0.0.1:8081/health.php | grep -qx 'ok'
mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null
php -r 'require "/var/www/html/app/database.php"; $pdo = lab_db("inventory_write"); $products = (int) $pdo->query("SELECT COUNT(*) FROM products")->fetchColumn(); $inventory = (int) $pdo->query("SELECT COUNT(*) FROM inventory")->fetchColumn(); exit($products >= 6 && $inventory === 6 ? 0 : 1);'
php -r 'require "/var/www/html/app/database.php"; $pdo = lab_db("catalog_write"); $state = $pdo->query("SELECT last_id FROM product_id_allocator WHERE allocator_id = 1")->fetchColumn(); $max = (int) $pdo->query("SELECT COALESCE(MAX(id), 0) FROM products")->fetchColumn(); exit($state !== false && (int) $state >= $max ? 0 : 1);'
test -d /var/lib/web-injection-lab
test -x /usr/bin/convert
