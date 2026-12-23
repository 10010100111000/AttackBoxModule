#!/usr/bin/env bash
set -euo pipefail
umask 022

mkdir -p /run/sshd /run/zm /run/motioneye /var/run/mysqld \
  /var/log/zm /var/log/motioneye /var/cache/zoneminder \
  /var/lib/zoneminder /var/lib/motioneye /var/lib/cctv \
  /var/tmp/zm /opt/video/backups

chown -R mysql:mysql /var/lib/mysql /var/run/mysqld
chown -R www-data:www-data /var/lib/zoneminder /var/cache/zoneminder /var/log/zm /run/zm
chown -R video:video /opt/video
chmod 0755 /opt/video /opt/video/backups

if [ ! -f /var/lib/cctv/accounts-initialized ]; then
  printf 'mark:opensesame\nsa_mark:X1l9fx1ZjS7RZb\n' | chpasswd
  install -o sa_mark -g sa_mark -m 0444 /opt/cctv/flags/user.txt /home/sa_mark/user.txt
  install -o root -g root -m 0400 /opt/cctv/flags/root.txt /root/root.txt
  touch /var/lib/cctv/accounts-initialized
fi

ssh-keygen -A >/dev/null 2>&1
chmod 0644 /etc/motioneye/motion.conf
chmod 0644 /etc/motioneye/motioneye.conf
chmod 0644 /etc/motioneye/camera-1.conf 2>/dev/null || true

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
