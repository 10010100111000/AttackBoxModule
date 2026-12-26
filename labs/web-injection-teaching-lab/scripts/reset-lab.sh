#!/bin/sh
set -eu
DATA_DIR="${LAB_DATA_DIR:-/var/lib/web-injection-lab}"
UPLOAD_DIR="${LAB_UPLOAD_DIR:-$DATA_DIR/uploads}"

rm -f "$DATA_DIR/products.json" "$DATA_DIR/coupons.json" "$DATA_DIR/users.json"
rm -rf "$DATA_DIR/documents" "$DATA_DIR/product-files" "$DATA_DIR/audit" "$UPLOAD_DIR"
rm -f /var/www/html/public/uploads/thumbs/* /var/www/html/public/uploads/previews/* /tmp/web-injection-proxy-smuggled
mkdir -p "$DATA_DIR/documents" "$DATA_DIR/product-files" "$UPLOAD_DIR/source" /var/www/html/public/uploads/thumbs /var/www/html/public/uploads/previews
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -e "DROP DATABASE IF EXISTS northstar;"
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot < /opt/web-injection-lab/database/schema.sql
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot < /opt/web-injection-lab/database/allocator.sql
php /usr/local/bin/web-injection-seed-products
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot < /opt/web-injection-lab/database/seed-inventory.sql
cp /opt/web-injection-lab/seed/coupons.json "$DATA_DIR/coupons.json"
cp /opt/web-injection-lab/seed/users.json "$DATA_DIR/users.json"
mkdir -p "$DATA_DIR/audit"
cp -R /opt/web-injection-lab/seed/audit/. "$DATA_DIR/audit/"
cp -R /opt/web-injection-lab/seed/documents/. "$DATA_DIR/documents/"
cp -R /opt/web-injection-lab/seed/product-files/. "$DATA_DIR/product-files/"
chown -R www-data:www-data "$DATA_DIR" /var/www/html/public/uploads
echo "Web Injection Lab data reset."
