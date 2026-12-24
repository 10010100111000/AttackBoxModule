#!/bin/sh
set -eu

DATA_DIR="${LAB_DATA_DIR:-/var/lib/web-injection-lab}"
UPLOAD_DIR="${LAB_UPLOAD_DIR:-$DATA_DIR/uploads}"

mkdir -p "$DATA_DIR/documents" "$UPLOAD_DIR/source" \
  /var/www/html/public/uploads/thumbs \
  /var/www/html/public/uploads/previews

for seed in products.json coupons.json users.json; do
  if [ ! -s "$DATA_DIR/$seed" ]; then
    cp "/opt/web-injection-lab/seed/$seed" "$DATA_DIR/$seed"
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

exec apache2-foreground
