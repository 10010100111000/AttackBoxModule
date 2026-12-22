# Original FriendZone: Ubuntu 18.04 / Apache 2.4.29 / BIND 9.11 / Samba 4.7 / Python 2.7.
# Modern Ubuntu 24.04 / Apache 2.4 / BIND 9 / Samba / PHP 8.3 / Python 3.12 are used here.
# Original SMB shares, open DNS AXFR, authenticated PHP LFI, credential pivot, and
# root-cron writable Python os.py library hijack are faithfully preserved.
FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 \
    libapache2-mod-php \
    php-cli \
    samba \
    bind9 \
    bind9-utils \
    dnsutils \
    vsftpd \
    openssh-server \
    cron \
    python3 \
    openssl \
    curl \
    netcat-openbsd \
    iproute2 \
    ca-certificates \
 && a2enmod ssl rewrite \
 && rm -rf /var/lib/apt/lists/* /var/www/html/*

RUN useradd -m -d /home/friend -s /bin/bash friend \
 && usermod -p '$6$fz2019$GFBXagycQlQPPbFmPHAUhtWtK8ZmbQL/n/CuaTtzAiKnsL63CMcOpkLx.7p1kVuJq9Jk3mJ0H3uAVSkroNPyC0' friend \
 && mkdir -p /var/www/html/wordpress \
             /var/www/friendzone/admin \
             /var/www/friendzone/js/js \
             /var/www/admin/images \
             /var/www/uploads \
             /var/www/friendzoneportal \
             /var/www/friendzoneportaladmin \
             /var/www/empty404 \
             /etc/hole \
             /etc/general \
             /etc/Development \
             /etc/bind/zones \
             /opt/server_admin \
             /run/sshd \
             /run/samba \
             /var/run/vsftpd/empty \
 && openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
      -subj "/C=JO/ST=CODERED/L=CODERED/O=CODERED/CN=friendzone.red" \
      -keyout /etc/ssl/private/friendzone.key \
      -out /etc/ssl/certs/friendzone.crt

COPY config/apache/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY config/apache/friendzone-ssl.conf /etc/apache2/sites-available/friendzone-ssl.conf
COPY config/bind/named.conf.local /etc/bind/named.conf.local
COPY config/bind/db.friendzone.red /etc/bind/zones/db.friendzone.red
COPY config/bind/db.friendzoneportal.red /etc/bind/zones/db.friendzoneportal.red
COPY config/samba/smb.conf /etc/samba/smb.conf
COPY config/vsftpd.conf /etc/vsftpd.conf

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
COPY flags/manifest.json /opt/friendzone-manifest.json

RUN set -eux; \
    a2ensite friendzone-ssl; \
    sed -i 's/^PasswordAuthentication.*/PasswordAuthentication yes/; s/^#PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config; \
    chmod 0644 /var/www/mysql_data.conf /etc/general/creds.txt /opt/server_admin/reporter.py; \
    chmod 0777 /etc/Development; \
    chmod 0755 /etc/general /etc/hole /home/friend /usr/local/bin/friendzone-entrypoint /usr/local/bin/friendzone-healthcheck; \
    printf '%s\n' 'TTP{friendzone_user_e4a1c9b2}' > /home/friend/user.txt; \
    chown friend:friend /home/friend/user.txt; \
    chmod 0644 /home/friend/user.txt; \
    printf '%s\n' 'TTP{friendzone_root_7f3d8a05}' > /root/root.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    rm -f /opt/friendzone-manifest.json; \
    chown root:friend /usr/lib/python3.12/os.py; \
    chmod 0664 /usr/lib/python3.12/os.py; \
    sed -i '/pam_loginuid\.so/d' /etc/pam.d/cron; \
    printf '* * * * * root /usr/bin/python3 -X frozen_modules=off /opt/server_admin/reporter.py >/dev/null 2>&1\n' > /etc/cron.d/friendzone-reporter; \
    chmod 0644 /etc/cron.d/friendzone-reporter; \
    apache2ctl -t; \
    find /var/www -name '*.php' -exec php -l {} \; ; \
    named-checkconf; \
    named-checkzone friendzone.red /etc/bind/zones/db.friendzone.red; \
    named-checkzone friendzoneportal.red /etc/bind/zones/db.friendzoneportal.red; \
    testparm -s /etc/samba/smb.conf >/dev/null

EXPOSE 21 22 53/tcp 53/udp 80 139 443 445

HEALTHCHECK --interval=15s --timeout=8s --start-period=20s --retries=3 CMD ["/usr/local/bin/friendzone-healthcheck"]

ENTRYPOINT ["/usr/local/bin/friendzone-entrypoint"]
