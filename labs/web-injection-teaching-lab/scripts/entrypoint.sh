#!/bin/sh
set -eu

DATA_DIR="${LAB_DATA_DIR:-/var/lib/web-injection-lab}"
UPLOAD_DIR="${LAB_UPLOAD_DIR:-$DATA_DIR/uploads}"
DB_DIR="/var/lib/mysql"
DB_SOCKET="/run/mysqld/mysqld.sock"

mkdir -p /run/mysqld "$DB_DIR"
chown -R mysql:mysql /run/mysqld "$DB_DIR"

if [ ! -d "$DB_DIR/mysql" ]; then
    mariadb-install-db --user=mysql --datadir="$DB_DIR" \
        --auth-root-authentication-method=socket --skip-test-db \
        >/tmp/web-injection-mariadb-install.log 2>&1
fi

mariadbd --user=mysql --datadir="$DB_DIR" --socket="$DB_SOCKET" \
    --pid-file=/run/mysqld/mysqld.pid --log-error=/tmp/web-injection-mariadb.log &
DB_PID=$!
database_ready=false
for attempt in $(seq 1 30); do
    if mariadb-admin --protocol=socket --socket="$DB_SOCKET" -uroot ping --silent >/dev/null 2>&1; then
        database_ready=true
        break
    fi
    sleep 1
done
if [ "$database_ready" != true ] || ! kill -0 "$DB_PID" 2>/dev/null; then
    cat /tmp/web-injection-mariadb-install.log /tmp/web-injection-mariadb.log >&2 || true
    exit 1
fi

mariadb --protocol=socket --socket="$DB_SOCKET" -uroot < /opt/web-injection-lab/database/schema.sql
mariadb --protocol=socket --socket="$DB_SOCKET" -uroot < /opt/web-injection-lab/database/allocator.sql
product_count="$(mariadb --protocol=socket --socket="$DB_SOCKET" -uroot -Nse 'SELECT COUNT(*) FROM northstar.products')"
if [ "$product_count" -eq 0 ]; then
    php /usr/local/bin/web-injection-seed-products
fi
mariadb --protocol=socket --socket="$DB_SOCKET" -uroot < /opt/web-injection-lab/database/seed-inventory.sql

mkdir -p "$DATA_DIR/documents" "$UPLOAD_DIR/source" \
  /var/www/html/public/uploads/thumbs \
  /var/www/html/public/uploads/previews

for seed in coupons.json users.json; do
    if [ ! -s "$DATA_DIR/$seed" ]; then
        cp "/opt/web-injection-lab/seed/$seed" "$DATA_DIR/$seed"
    fi
done

# Versioned private operational records are seeded on first startup only.
mkdir -p "$DATA_DIR/audit"
for seed_file in /opt/web-injection-lab/seed/audit/*; do
    [ -f "$seed_file" ] || continue
    target_file="$DATA_DIR/audit/$(basename "$seed_file")"
    if [ ! -e "$target_file" ]; then
        cp "$seed_file" "$target_file"
    fi
done

for seed_file in /opt/web-injection-lab/seed/documents/*; do
    [ -f "$seed_file" ] || continue
    target_file="$DATA_DIR/documents/$(basename "$seed_file")"
    if [ ! -e "$target_file" ]; then
        cp "$seed_file" "$target_file"
    fi
done

for seed_file in /opt/web-injection-lab/seed/product-files/public/* /opt/web-injection-lab/seed/product-files/private/*; do
    [ -f "$seed_file" ] || continue
    relative_path="${seed_file#/opt/web-injection-lab/seed/product-files/}"
    target_file="$DATA_DIR/product-files/$relative_path"
    mkdir -p "$(dirname "$target_file")"
    if [ ! -e "$target_file" ]; then
        cp "$seed_file" "$target_file"
    fi
done

chown -R www-data:www-data "$DATA_DIR" /var/www/html/public/uploads
chmod 0750 "$DATA_DIR"
chmod 0750 "$UPLOAD_DIR" "$UPLOAD_DIR/source"
chmod 0755 /var/www/html/public/uploads /var/www/html/public/uploads/thumbs /var/www/html/public/uploads/previews

php /usr/local/bin/web-injection-recover-catalog-files

exec apache2-foreground
