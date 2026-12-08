#!/usr/bin/env bash
set -Eeuo pipefail
GITEA=/usr/local/bin/gitea
GITEA_CONFIG=/home/developer/gitea/custom/conf/app.ini
GITEA_WORK=/home/developer/gitea
mkdir -p /run/sshd /run/apache2 /var/lock/apache2 /var/log/apache2
mkdir -p /home/developer/gitea/data/gitea /home/developer/gitea/data/git/repositories /opt/app/tickets /opt/app/static/assets/images /opt/scripts /var/backups/titanic
chmod 0755 /home/developer /home/developer/gitea /home/developer/gitea/data
chmod 0700 /opt/titanic/flags
chmod 0400 /opt/titanic/flags/*.txt /opt/titanic/flags/releases/*.json
install -d -o root -g www-data -m 0750 /var/backups/titanic
chown root:www-data /var/backups/titanic/booking-archive.json
chmod 0440 /var/backups/titanic/booking-archive.json
# Generate per-container SSH host keys at first boot, not in the shared image layer.
ssh-keygen -A
chown -R developer:developer /home/developer/gitea
chown -R www-data:www-data /opt/app/tickets
chmod 0750 /opt/app/tickets
chown root:developer /opt/app/static/assets/images
chmod 0770 /opt/app/static/assets/images
chown root:developer /opt/app/static/assets/images/metadata.log /opt/app/static/assets/images/*.jpg
chmod 0640 /opt/app/static/assets/images/metadata.log /opt/app/static/assets/images/*.jpg
install -o developer -g developer -m 0400 /opt/titanic/flags/user.txt /home/developer/user.txt
install -o root -g root -m 0400 /opt/titanic/flags/root.txt /root/root.txt
if [[ ! -s /home/developer/gitea/data/gitea/gitea.db ]]; then
  runuser -u developer -- env HOME=/home/developer USER=developer GITEA_WORK_DIR="$GITEA_WORK" "$GITEA" --config "$GITEA_CONFIG" migrate
fi
if ! runuser -u developer -- env HOME=/home/developer USER=developer GITEA_WORK_DIR="$GITEA_WORK" "$GITEA" --config "$GITEA_CONFIG" admin user list 2>/dev/null | grep -qi 'developer'; then
  runuser -u developer -- env HOME=/home/developer USER=developer GITEA_WORK_DIR="$GITEA_WORK" "$GITEA" --config "$GITEA_CONFIG" admin user create --username developer --password 25282528 --email developer@titanic.trytopwn.test --must-change-password=false
fi
PIDS=()
start_service(){ local name="$1"; shift; "$@" & PIDS+=("$!"); echo "[titanic] started $name pid=$!"; }
start_service gitea runuser -u developer -- env HOME=/home/developer USER=developer GITEA_WORK_DIR="$GITEA_WORK" "$GITEA" --config "$GITEA_CONFIG" web
for attempt in $(seq 1 90); do
  if curl -fsS http://127.0.0.1:3000/ >/dev/null 2>&1; then break; fi
  sleep 1
done
curl -fsS http://127.0.0.1:3000/ >/dev/null
python3 /usr/local/lib/titanic/seed_gitea.py
chmod 0750 /home/developer/gitea/data/git /home/developer/gitea/data/git/repositories
chmod 0644 /home/developer/gitea/data/gitea/gitea.db
start_service flask runuser -u www-data -- /usr/bin/python3 /opt/app/app.py
start_service sshd /usr/sbin/sshd -D -e
start_service cron /usr/sbin/cron -f
exec apachectl -D FOREGROUND
