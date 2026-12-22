#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/ >/dev/null
php -r '$pdo = new PDO("mysql:host=localhost;dbname=Magic", "theseus", "iamkingtheseus"); $pdo->query("SELECT 1")->fetchColumn();' >/dev/null
ss -lnt | grep -q ':22[[:space:]]'
MYSQL_PWD='local-db-only' mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null 2>&1   || mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root ping --silent >/dev/null 2>&1
