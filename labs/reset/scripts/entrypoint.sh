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
for key_type in rsa ed25519; do
 key_file="/etc/ssh/ssh_host_${key_type}_key"
 if [ ! -s "$key_file" ]; then
  if [ "$key_type" = "rsa" ]; then
   ssh-keygen -q -t rsa -b 3072 -N "" -f "$key_file"
  else
   ssh-keygen -q -t ed25519 -N "" -f "$key_file"
  fi
 fi
done
sshd -t -f /etc/ssh/sshd_config
if ! runuser -u sadm -- env HOME=/home/sadm tmux has-session -t sadm_session 2>/dev/null; then
 runuser -u sadm -- env HOME=/home/sadm TERM=xterm tmux new-session -d -s sadm_session
 SADM_PASSWORD="$(cat /root/.sadm-password)"
 sleep 0.3
 runuser -u sadm -- env HOME=/home/sadm TERM=xterm tmux send-keys -t sadm_session "echo $SADM_PASSWORD | sudo -S -p '' -v && sudo -n /usr/bin/nano /etc/firewall.sh" C-m
fi
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
