#!/bin/bash
set -euo pipefail
rm -f /var/www/html/index.html
for daemon in /usr/sbin/in.rexecd /usr/sbin/in.rlogind /usr/sbin/in.rshd; do test -x "$daemon"; done
useradd --uid 1000 --create-home --user-group --shell /bin/bash local
useradd --uid 1001 --create-home --user-group --shell /bin/bash sadm
printf 'sadm:%s\n' "$(cat /root/.sadm-password)" | chpasswd
passwd -l local >/dev/null 2>&1 || true
chmod 0700 /home/local
chown sadm:sadm /home/sadm
chmod 0755 /home/sadm
printf '+ sadm\n' > /home/sadm/.rhosts
chown sadm:sadm /home/sadm/.rhosts
chmod 0600 /home/sadm/.rhosts
ln -sf /dev/null /home/sadm/.bash_history
chown -h sadm:sadm /home/sadm/.bash_history
install -o root -g root -m 0644 /opt/reset/seed/user.txt /home/sadm/user.txt
install -o root -g root -m 0600 /opt/reset/seed/root.txt /root/root_279e22f8.txt
chmod 0644 /home/sadm/user.txt
chmod 0600 /root/root_279e22f8.txt
chmod 0700 /opt/reset/seed
chmod 0400 /opt/reset/seed/*.txt
install -m 0644 /opt/reset/config/000-default.conf /etc/apache2/sites-available/000-default.conf
install -m 0644 /opt/reset/config/inetd.conf /etc/inetd.conf
install -m 0644 /opt/reset/config/hosts.equiv /etc/hosts.equiv
install -m 0644 /opt/reset/config/pam-rlogin /etc/pam.d/rlogin
install -m 0644 /opt/reset/config/pam-rsh /etc/pam.d/rsh
install -m 0644 /opt/reset/config/pam-rexec /etc/pam.d/rexec
install -m 0440 /opt/reset/config/sudoers-reset-sadm /etc/sudoers.d/reset-sadm
install -m 0644 /opt/reset/config/sshd_config /etc/ssh/sshd_config
install -m 0644 /opt/reset/config/supervisord.conf /etc/supervisor/supervisord.conf
visudo -cf /etc/sudoers.d/reset-sadm
a2enmod php8.1 >/dev/null
a2ensite 000-default >/dev/null
ssh-keygen -A
usermod -a -G adm www-data
for service in "exec 512" "login 513" "shell 514"; do
  name="${service%% *}"
  port="${service##* }"
  if ! getent services "$name" tcp >/dev/null 2>&1; then
    printf '%s %s/tcp\n' "$name" "$port" >> /etc/services
  fi
done
getent services exec tcp >/dev/null
getent services login tcp >/dev/null
getent services shell tcp >/dev/null
sed -i '/imklog/d' /etc/rsyslog.conf
install -d -o root -g adm -m 0755 /var/log/apache2
touch /var/log/apache2/access.log /var/log/apache2/error.log /var/log/syslog /var/log/auth.log
chown root:adm /var/log/apache2/access.log /var/log/apache2/error.log
chmod 0640 /var/log/apache2/access.log /var/log/apache2/error.log
chown syslog:adm /var/log/syslog /var/log/auth.log
chmod 0640 /var/log/syslog /var/log/auth.log
cat > /etc/firewall.sh <<'SCRIPT'
#!/bin/bash
# Legacy firewall maintenance script.
iptables -F
iptables -P INPUT ACCEPT
SCRIPT
chown root:root /etc/firewall.sh
chmod 0755 /etc/firewall.sh
install -d -o root -g root -m 0755 /run/sshd /var/log/supervisor
install -d -o root -g root -m 0757 /var/www/html/private_34eee5d2
chown root:root /var/www/html/private_34eee5d2
chmod 0757 /var/www/html/private_34eee5d2
