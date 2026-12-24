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

chown -R www-data:www-data "$DATA_DIR" /var/www/html/public/uploads
chmod 0750 "$DATA_DIR"
chmod 0750 "$UPLOAD_DIR" "$UPLOAD_DIR/source"
chmod 0755 /var/www/html/public/uploads /var/www/html/public/uploads/thumbs /var/www/html/public/uploads/previews

# Internal supplier stock API: one additional process inside this same Lab container.
su -s /bin/sh -c 'php -S 127.0.0.1:8081 -t /opt/web-injection-lab/internal-backend /opt/web-injection-lab/internal-backend/router.php' www-data >/tmp/web-injection-internal-backend.log 2>&1 &
BACKEND_PID=$!
backend_ready=false
for attempt in $(seq 1 30); do
    if curl --fail --silent --show-error --max-time 2 http://127.0.0.1:8081/health.php 2>/dev/null | grep -qx 'ok'; then
        backend_ready=true
        break
    fi
    sleep 1
done
if [ "$backend_ready" != true ] || ! kill -0 "$BACKEND_PID" 2>/dev/null; then
    cat /tmp/web-injection-internal-backend.log >&2
    exit 1
fi

exec apache2-foreground
