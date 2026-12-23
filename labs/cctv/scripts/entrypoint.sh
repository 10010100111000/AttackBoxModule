#!/usr/bin/env bash
set -euo pipefail
umask 022

mkdir -p /run/sshd /run/zm /run/motioneye /var/run/mysqld \
  /var/log/zm /var/log/motioneye /var/cache/zoneminder \
  /var/lib/zoneminder /var/lib/motioneye /var/lib/cctv \
  /var/tmp/zm /opt/video/backups

chown -R mysql:mysql /var/lib/mysql /var/run/mysqld
chown -R www-data:www-data /var/lib/zoneminder /var/cache/zoneminder /var/log/zm /run/zm
chown root:root /opt/video /opt/video/backups
chmod 0755 /opt/video /opt/video/backups

if [ ! -f /var/lib/cctv/accounts-initialized ]; then
  printf 'mark:opensesame\nsa_mark:X1l9fx1ZjS7RZb\n' | chpasswd
  install -o sa_mark -g sa_mark -m 0600 /opt/cctv/flags/user.txt /home/sa_mark/user.txt
  install -o root -g root -m 0400 /opt/cctv/flags/root.txt /root/root.txt
  touch /var/lib/cctv/accounts-initialized
fi

if [ ! -f /var/lib/cctv/motioneye-initialized ]; then
  install -d -o root -g root -m 0755 /etc/motioneye /var/lib/motioneye /var/log/motioneye /run/motioneye
  install -o root -g root -m 0644 /opt/cctv/config/motioneye.conf /etc/motioneye/motioneye.conf
  install -o root -g root -m 0644 /opt/cctv/config/motion.conf /etc/motioneye/motion.conf
  /opt/motioneye-venv/bin/python /opt/cctv/seed-motioneye.py
  chmod 0644 /etc/motioneye/motion.conf /etc/motioneye/motioneye.conf
  find /etc/motioneye -maxdepth 1 -type f -name 'camera-*.conf' -exec chmod 0644 {} \;
  touch /var/lib/cctv/motioneye-initialized
fi

ssh-keygen -A >/dev/null 2>&1

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
