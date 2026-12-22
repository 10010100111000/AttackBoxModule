# Original FriendZone: Ubuntu 18.04 / Apache 2.4.29 / BIND 9.11 / Samba 4.7 / Python 2.7.
# Lightweight Alpine 3.20 / Apache 2.4 / PHP 8.3 / BIND 9 / Samba 4.19 / Python 3.12 are used here
# to minimize image footprint and runtime memory while preserving all native services and attack paths.
FROM alpine:3.20

RUN apk add --no-cache \
    apache2 \
    apache2-ssl \
    php83 \
    php83-apache2 \
    bind \
    bind-tools \
    samba-server \
    vsftpd \
    openssh-server \
    python3 \
    bash \
    curl \
    openssl \
    ca-certificates \
 && (getent group www-data >/dev/null || addgroup -S www-data) \
 && (id -u www-data >/dev/null 2>&1 || adduser -S -D -H -s /sbin/nologin -G www-data www-data) \
 && adduser -D -h /home/friend -s /bin/bash friend \
 && printf 'friend:%s\n' '$6$fz2019$GFBXagycQlQPPbFmPHAUhtWtK8ZmbQL/n/CuaTtzAiKnsL63CMcOpkLx.7p1kVuJq9Jk3mJ0H3uAVSkroNPyC0' | chpasswd -e \
 && mkdir -p /var/www/html/wordpress \
             /var/www/friendzone/admin \
             /var/www/friendzone/js/js \
             /var/www/admin/images \
             /var/www/uploads/files \
             /var/www/friendzoneportal \
             /var/www/friendzoneportaladmin \
             /var/www/empty404 \
             /etc/Files \
             /etc/general \
             /etc/Development \
             /etc/bind/zones \
             /etc/ssl/private \
             /etc/ssl/certs \
             /opt/server_admin \
             /run/sshd \
             /run/samba \
             /run/apache2 \
             /var/log/apache2 \
             /var/run/vsftpd/empty \
 && ssh-keygen -A \
 && openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
      -subj "/C=JO/ST=CODERED/L=CODERED/O=CODERED/CN=friendzone.red" \
      -keyout /etc/ssl/private/friendzone.key \
      -out /etc/ssl/certs/friendzone.crt

COPY config/apache/000-default.conf /etc/apache2/conf.d/000-default.conf
COPY config/apache/friendzone-ssl.conf /etc/apache2/conf.d/friendzone-ssl.conf
COPY config/bind/named.conf /etc/bind/named.conf
COPY config/bind/db.friendzone.red /etc/bind/zones/db.friendzone.red
COPY config/bind/db.friendzoneportal.red /etc/bind/zones/db.friendzoneportal.red
COPY config/samba/smb.conf /etc/samba/smb.conf
COPY config/vsftpd.conf /etc/vsftpd/vsftpd.conf

COPY site/html/ /var/www/html/
COPY site/friendzone/ /var/www/friendzone/
COPY site/admin/ /var/www/admin/
COPY site/uploads/ /var/www/uploads/
COPY site/friendzoneportal/ /var/www/friendzoneportal/
COPY site/friendzoneportaladmin/ /var/www/friendzoneportaladmin/
COPY site/mysql_data.conf /var/www/mysql_data.conf
COPY site/general/creds.txt /etc/general/creds.txt

COPY scripts/reporter.py /opt/server_admin/reporter.py
COPY scripts/entrypoint.sh /usr/local/bin/friendzone-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/friendzone-healthcheck

RUN set -eux; \
    rm -f /etc/apache2/conf.d/default.conf /etc/apache2/conf.d/ssl.conf; \
    sed -i 's/^#LoadModule rewrite_module/LoadModule rewrite_module/; s/^User apache/User www-data/; s/^Group apache/Group www-data/' /etc/apache2/httpd.conf; \
    sed -i 's/StartServers.*/StartServers 1/; s/MinSpareServers.*/MinSpareServers 1/; s/MaxSpareServers.*/MaxSpareServers 2/; s/MaxRequestWorkers.*/MaxRequestWorkers 16/' /etc/apache2/conf.d/mpm.conf; \
    sed -i 's/^#PasswordAuthentication.*/PasswordAuthentication yes/; s/^PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config; \
    chmod 0644 /var/www/mysql_data.conf /etc/general/creds.txt /opt/server_admin/reporter.py; \
    chmod 0777 /etc/Development; \
    chmod 0755 /etc/general /etc/Files /home/friend /usr/local/bin/friendzone-entrypoint /usr/local/bin/friendzone-healthcheck; \
    printf '%s\n' 'TTP{friendzone_user_e4a1c9b2}' > /home/friend/user.txt; \
    chown friend:friend /home/friend/user.txt; \
    chmod 0600 /home/friend/user.txt; \
    printf '%s\n' 'TTP{friendzone_root_7f3d8a05}' > /root/root.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown root:friend /usr/lib/python3.12/os.py; \
    chmod 0664 /usr/lib/python3.12/os.py; \
    printf '* * * * * /usr/bin/python3 -X frozen_modules=off /opt/server_admin/reporter.py >/dev/null 2>&1\n' > /etc/crontabs/root; \
    chmod 0600 /etc/crontabs/root; \
    httpd -t; \
    find /var/www -name '*.php' -exec php83 -l {} \; ; \
    named-checkconf /etc/bind/named.conf; \
    named-checkzone friendzone.red /etc/bind/zones/db.friendzone.red; \
    named-checkzone friendzoneportal.red /etc/bind/zones/db.friendzoneportal.red

EXPOSE 21 22 53/tcp 53/udp 80 139 443 445

HEALTHCHECK --interval=15s --timeout=8s --start-period=20s --retries=3 CMD ["/usr/local/bin/friendzone-healthcheck"]

ENTRYPOINT ["/usr/local/bin/friendzone-entrypoint"]
