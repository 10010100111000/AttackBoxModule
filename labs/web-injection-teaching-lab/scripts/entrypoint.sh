#!/bin/sh
set -eu

DATA_DIR="${LAB_DATA_DIR:-/var/lib/web-injection-lab}"
UPLOAD_DIR="${LAB_UPLOAD_DIR:-$DATA_DIR/uploads}"

mkdir -p "$DATA_DIR/documents" "$UPLOAD_DIR/source" \
  /var/www/html/public/uploads/thumbs

for seed in products.json coupons.json users.json; do
  if [ ! -s "$DATA_DIR/$seed" ]; then
    cp "/opt/web-injection-lab/seed/$seed" "$DATA_DIR/$seed"
  fi
done

if [ -z "$(find "$DATA_DIR/documents" -mindepth 1 -maxdepth 1 -print -quit)" ]; then
  cp -R /opt/web-injection-lab/seed/documents/. "$DATA_DIR/documents/"
fi

chown -R www-data:www-data "$DATA_DIR" /var/www/html/public/uploads
chmod 0750 "$DATA_DIR"
chmod 0750 "$UPLOAD_DIR" "$UPLOAD_DIR/source"
chmod 0755 /var/www/html/public/uploads /var/www/html/public/uploads/thumbs

exec apache2-foreground
