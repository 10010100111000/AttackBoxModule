#!/bin/bash
set -euo pipefail
DB_PATH=/var/www/html/private_34eee5d2/db.sqlite
install -d -o root -g root -m 0757 /var/www/html/private_34eee5d2
if [ ! -s "$DB_PATH" ]; then php /opt/reset/scripts/init_db.php; fi
chown root:root "$DB_PATH"
chmod 0666 "$DB_PATH"
for log in /var/log/apache2/access.log /var/log/apache2/error.log; do
 touch "$log"; chown root:adm "$log"; chmod 0640 "$log"
done
for log in /var/log/syslog /var/log/auth.log; do
 touch "$log"; chown syslog:adm "$log"; chmod 0640 "$log"
done
ssh-keygen -A
if ! runuser -u sadm -- env HOME=/home/sadm tmux has-session -t sadm_session 2>/dev/null; then
 runuser -u sadm -- env HOME=/home/sadm TERM=xterm tmux new-session -d -s sadm_session
 SADM_PASSWORD="$(cat /root/.sadm-password)"
 sleep 0.3
 runuser -u sadm -- env HOME=/home/sadm TERM=xterm tmux send-keys -t sadm_session "echo $SADM_PASSWORD | sudo -S nano /etc/firewall.sh" C-m
fi
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
