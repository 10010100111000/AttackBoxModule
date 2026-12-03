#!/bin/bash
set -euo pipefail

grep -q 'cat.trytopwn.test' /etc/hosts || printf '127.0.0.1 cat.trytopwn.test\n' >> /etc/hosts
mkdir -p /var/www/cat.trytopwn.test/uploads /var/www/flags /databases /var/mail \
    /run/sshd /run/supervisor /var/log/apache2 /var/log/supervisor \
    /home/jobert/.cache/cat-reviewer
chown -R jobert:jobert /home/jobert/.cache

if [ ! -x /usr/local/bin/gitea ]; then
    xz -dc /opt/gitea.xz > /usr/local/bin/gitea.tmp
    chmod 0755 /usr/local/bin/gitea.tmp
    mv /usr/local/bin/gitea.tmp /usr/local/bin/gitea
fi

if [ ! -s /databases/cat.db ]; then
    sqlite3 /databases/cat.db < /opt/cat/schema.sql
fi
chown www-data:www-data /databases/cat.db
chmod 0660 /databases/cat.db
chown -R www-data:www-data /var/www/cat.trytopwn.test
chmod 0755 /var/www/cat.trytopwn.test
chmod 0775 /var/www/cat.trytopwn.test/uploads

install -o root -g www-data -m 0440 /opt/cat/flags/web.txt /var/www/flags/web.txt
install -o axel -g axel -m 0400 /opt/cat/flags/user.txt /home/axel/user.txt
install -o root -g root -m 0600 /opt/cat/flags/root.txt /root/root.txt

printf 'root:%s\naxel:%s\nrosa:%s\n' \
    'IKw75eR0MR7CMIxhH0' \
    'aNdZwgC4tI9gnVXv_e3Q' \
    'soyunaprincesarosa' | chpasswd
ssh-keygen -A
passwd -l jobert >/dev/null 2>&1 || true

cat > /var/mail/axel <<'MAIL'
From rosa@cat.trytopwn.test Sat Sep 28 04:51:50 2024
Return-Path: <rosa@cat.trytopwn.test>
From: rosa@cat.trytopwn.test
To: axel@cat.trytopwn.test
Subject: New cat services

Hi Axel,

We are planning to launch new cat-related web services, including a cat care website and other projects. Please send an email to jobert@localhost with information about your Gitea repository. Jobert will check if it is a promising service that we can develop.

Important note: Be sure to include a clear description of the idea so that I can understand it properly. I will review the whole repository.

From rosa@cat.trytopwn.test Sat Sep 28 05:05:28 2024
Return-Path: <rosa@cat.trytopwn.test>
From: rosa@cat.trytopwn.test
To: axel@cat.trytopwn.test
Subject: Employee management

We are currently developing an employee management system. Each sector administrator will be assigned a specific role, while each employee will be able to consult their assigned tasks. The project is still under development and is hosted in our private Gitea. You can visit the repository at: http://localhost:3000/administrator/Employee-management/. In addition, you can consult the README file, highlighting updates and other important details, at: http://localhost:3000/administrator/Employee-management/raw/branch/main/README.md.
MAIL
touch /var/mail/jobert
chown axel:mail /var/mail/axel
chown jobert:mail /var/mail/jobert
chmod 0660 /var/mail/axel /var/mail/jobert
chown root:mail /var/mail
chmod 1775 /var/mail

touch /var/log/apache2/access.log /var/log/apache2/error.log /var/log/apache2/other_vhosts_access.log
chown root:adm /var/log/apache2
chown root:adm /var/log/apache2/*.log
chmod 0750 /var/log/apache2
chmod 0640 /var/log/apache2/*.log

if [ ! -d /var/www/cat.trytopwn.test/.git ]; then
    runuser -u www-data -- git -C /var/www/cat.trytopwn.test init -b master
fi
runuser -u www-data -- git -C /var/www/cat.trytopwn.test config user.name Axel
runuser -u www-data -- git -C /var/www/cat.trytopwn.test config user.email axel2017@gmail.com
runuser -u www-data -- git -C /var/www/cat.trytopwn.test add -A
if ! runuser -u www-data -- git -C /var/www/cat.trytopwn.test rev-parse --verify HEAD >/dev/null 2>&1; then
    runuser -u www-data -- git -C /var/www/cat.trytopwn.test commit -m "Cat v1"
fi
chmod -R a+rX /var/www/cat.trytopwn.test/.git

/opt/cat/scripts/init-gitea.sh
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf
