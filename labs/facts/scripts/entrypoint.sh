#!/bin/bash
set -euo pipefail

MINIO_ROOT_USER_VALUE="facts-root"
MINIO_ROOT_PASSWORD_VALUE="facts-root-password-change-for-lab"
export FACTS_S3_ACCESS_KEY="facts-cms"
export FACTS_S3_SECRET_KEY="facts-cms-secret-change-for-lab"

install -d -o minio -g minio -m 0750 /var/lib/minio-data
install -d -o trivia -g trivia -m 0750 /opt/factsapp/storage
install -d -o root -g root -m 0755 /run/sshd /run/nginx
install -o root -g william -m 0644 /opt/facts-seed/user.txt /home/william/user.txt
install -o root -g root -m 0600 /opt/facts-seed/root.txt /root/root.txt
rm -f /opt/facts-seed/user.txt /opt/facts-seed/root.txt

runuser -u minio -- env \
  MINIO_ROOT_USER="$MINIO_ROOT_USER_VALUE" \
  MINIO_ROOT_PASSWORD="$MINIO_ROOT_PASSWORD_VALUE" \
  /usr/local/bin/minio server /var/lib/minio-data \
    --address ":54321" --console-address "127.0.0.1:9001" &
MINIO_PID=$!

NGINX_PID=""
RAILS_PID=""
SSHD_PID=""
shutdown() {
  kill "$NGINX_PID" "$RAILS_PID" "$SSHD_PID" "$MINIO_PID" 2>/dev/null || true
}
trap shutdown EXIT TERM INT

/usr/local/sbin/facts-seed-minio

runuser -u trivia -- env \
  RAILS_ENV=production RACK_ENV=production \
  SECRET_KEY_BASE="$SECRET_KEY_BASE" \
  FACTS_S3_ACCESS_KEY="$FACTS_S3_ACCESS_KEY" \
  FACTS_S3_SECRET_KEY="$FACTS_S3_SECRET_KEY" \
  bash -lc 'cd /opt/factsapp && bundle exec rails db:migrate && bundle exec rails runner scripts/bootstrap-cms.rb'

ssh-keygen -A
chmod 0600 /home/trivia/.ssh/authorized_keys
chown -R trivia:trivia /home/trivia/.ssh
/usr/sbin/sshd -D -e &
SSHD_PID=$!

runuser -u trivia -- env \
  RAILS_ENV=production RACK_ENV=production \
  SECRET_KEY_BASE="$SECRET_KEY_BASE" \
  bash -lc 'cd /opt/factsapp && exec bundle exec puma -b tcp://127.0.0.1:3000 -e production' &
RAILS_PID=$!

/usr/sbin/nginx -g "daemon off;" &
NGINX_PID=$!

wait -n "$MINIO_PID" "$SSHD_PID" "$RAILS_PID" "$NGINX_PID"
