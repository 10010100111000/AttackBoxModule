#!/bin/sh
set -eu
# Immutable release Flags are baked into the image. Runtime never accepts,
# generates or rotates player Flags.
grep -Eq '^TTP\{[a-z2-7]{16}\}
grep -Eq '^TTP\{[a-z2-7]{16}\}$' /root/root.txt
chown root:dev /opt/editorial/web.txt
chmod 0640 /opt/editorial/web.txt
su -s /bin/sh dev -c 'test -r /opt/editorial/web.txt'
if su -s /bin/sh www-data -c 'test -r /opt/editorial/web.txt'; then
    echo "public web account must not read the Web-stage Flag" >&2
    exit 1
fi
chown dev:dev /home/dev/user.txt
chmod 0640 /home/dev/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
umask 022
mkdir -p /run/sshd /var/www/editorial/uploads /var/lib/editorial
chown www-data:www-data /var/www/editorial/uploads /var/lib/editorial
chmod 0700 /var/lib/editorial
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
su -s /bin/sh www-data -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:8000 public_app:app" &
su -s /bin/sh dev -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:5000 api_app:app" &
exec /usr/sbin/nginx -g 'daemon off;'
 /opt/editorial/web.txt
grep -Eq '^TTP\{[a-z2-7]{16}\}
grep -Eq '^TTP\{[a-z2-7]{16}\}$' /root/root.txt
chown dev:dev /home/dev/user.txt
chmod 0640 /home/dev/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
umask 022
mkdir -p /run/sshd /var/www/editorial/uploads /var/lib/editorial
chown www-data:www-data /var/www/editorial/uploads /var/lib/editorial
chmod 0700 /var/lib/editorial
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
su -s /bin/sh www-data -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:8000 public_app:app" &
su -s /bin/sh dev -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:5000 api_app:app" &
exec /usr/sbin/nginx -g 'daemon off;'
 /home/dev/user.txt
grep -Eq '^TTP\{[a-z2-7]{16}\}$' /root/root.txt
chown dev:dev /home/dev/user.txt
chmod 0640 /home/dev/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
umask 022
mkdir -p /run/sshd /var/www/editorial/uploads /var/lib/editorial
chown www-data:www-data /var/www/editorial/uploads /var/lib/editorial
chmod 0700 /var/lib/editorial
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/sshd -D -e &
su -s /bin/sh www-data -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:8000 public_app:app" &
su -s /bin/sh dev -c "cd /opt/editorial && exec /usr/local/bin/gunicorn -w 1 -b 127.0.0.1:5000 api_app:app" &
exec /usr/sbin/nginx -g 'daemon off;'
