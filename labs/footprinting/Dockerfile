FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive

RUN echo 'postfix postfix/mailname string northstar.ttp' | debconf-set-selections \
 && echo 'postfix postfix/main_mailer_type select Internet Site' | debconf-set-selections \
 && echo 'slapd slapd/no_configuration boolean true' | debconf-set-selections \
 && echo 'slapd slapd/domain string northstar.ttp' | debconf-set-selections
RUN printf '%s\n' \
    'postfix postfix/mailname string northstar.ttp' \
    'postfix postfix/main_mailer_type select Internet Site' \
    'slapd slapd/no_configuration boolean true' \
    'slapd slapd/domain string northstar.ttp' | debconf-set-selections \
 && apt-get update && apt-get install -y --no-install-recommends apache2 bind9 bind9-utils openssh-server vsftpd samba rsync tftpd-hpa snmpd redis-server memcached supervisor procps bash ca-certificates postfix dovecot-imapd dovecot-pop3d slapd ldap-utils postfix dovecot-imapd dovecot-pop3d slapd ldap-utils \
 && a2enmod dav dav_fs \
 && rm -rf /var/lib/apt/lists/* /var/www/html/* \
 && useradd --create-home --shell /bin/bash test \
 && echo 'test:123456' | chpasswd \
 && mkdir -p /run/sshd /run/samba /run/vsftpd/empty /run/redis /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/rsync/releases /srv/tftp /srv/webdav /etc/footprinting /var/lib/redis \
 && chown -R redis:redis /var/lib/redis /run/redis \
 && chown -R bind:bind /var/cache/bind /etc/bind/zones \
 && ssh-keygen -A \
 && rm -f /usr/bin/ssh /usr/bin/scp /usr/bin/sftp /usr/bin/ssh-keygen /usr/bin/redis-cli /usr/bin/redis-benchmark /usr/bin/smbclient /usr/bin/dig /usr/bin/nslookup /usr/bin/host /usr/bin/snmpwalk /usr/bin/snmpget /usr/bin/tftp
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/dovecot.conf /etc/dovecot/dovecot.conf
COPY config/slapd.conf /etc/ldap/slapd.conf
COPY config/ldap-seed.ldif /opt/footprinting/ldap-seed.ldif
COPY scripts/entrypoint.sh /usr/local/bin/footprinting-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/footprinting-healthcheck
COPY scripts/start-redis.sh /usr/local/bin/footprinting-start-redis
COPY scripts/start-memcached.sh /usr/local/bin/footprinting-start-memcached
RUN chmod 0700 /usr/local/bin/footprinting-entrypoint /usr/local/bin/footprinting-healthcheck /usr/local/bin/footprinting-start-redis /usr/local/bin/footprinting-start-memcached
EXPOSE 21 22 25 53/tcp 53/udp 69/udp 80 110 139 143 389 445 873 161/udp 6379 11211
HEALTHCHECK --interval=20s --timeout=8s --start-period=35s --retries=3 CMD ["/usr/local/bin/footprinting-healthcheck"]
ENTRYPOINT ["/usr/local/bin/footprinting-entrypoint"]
