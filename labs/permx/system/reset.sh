#!/bin/bash

/usr/bin/cp -f /root/backup/passwd /etc/passwd
/usr/bin/cp -f /root/backup/shadow /etc/shadow
/usr/bin/cp -f /root/backup/sudoers /etc/sudoers
/usr/bin/cp -f /root/backup/crontab /etc/crontab
/usr/bin/cp -f /root/backup/permx-cleanup /etc/cron.d/permx-cleanup
/usr/bin/chown root:root /etc/passwd /etc/shadow /etc/sudoers /etc/crontab /etc/cron.d/permx-cleanup
/usr/bin/chmod 0644 /etc/passwd /etc/crontab /etc/cron.d/permx-cleanup
/usr/bin/chmod 0640 /etc/shadow
/usr/bin/chmod 0440 /etc/sudoers
/usr/bin/setfacl -b /root/root.txt /etc/passwd /etc/shadow /etc/crontab /etc/sudoers /etc/cron.d/permx-cleanup 2>/dev/null || true
/usr/bin/find /home/mtz -type l ! -name "user.txt" -mmin -3 -exec rm -f {} \;
