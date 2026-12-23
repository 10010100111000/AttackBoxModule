FROM debian:bookworm-slim AS unfs3-build
RUN apt-get update \
 && apt-get install -y --no-install-recommends autoconf automake bison ca-certificates curl flex gcc libc6-dev libtirpc-dev make pkg-config \
 && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /src/unfs3 /stage \
 && curl -fsSL https://github.com/unfs3/unfs3/archive/refs/tags/unfs3-0.11.0.tar.gz | tar -xz --strip-components=1 -C /src/unfs3 \
 && cd /src/unfs3 \
 && ./bootstrap \
 && ./configure --prefix=/usr \
 && make -j2 \
 && make install DESTDIR=/stage

FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends debconf-utils \
 && printf '%s\n' \
    'postfix postfix/mailname string northstar.ttp' \
    'postfix postfix/main_mailer_type select Internet Site' \
    'slapd slapd/no_configuration boolean true' \
    'slapd slapd/domain string northstar.ttp' | debconf-set-selections \
 && apt-get install -y --no-install-recommends apache2 apache2-utils bind9 bind9-utils openssh-server vsftpd samba rsync tftpd-hpa snmpd redis-server memcached supervisor procps bash ca-certificates postfix dovecot-imapd dovecot-pop3d slapd mariadb-server postgresql inetutils-telnetd openbsd-inetd rsh-redone-server efingerd freeradius ngircd mosquitto mosquitto-clients rpcbind nfs-common \
 && test -x /usr/sbin/in.rshd \
 && test -x /usr/sbin/efingerd \
 && test -x /usr/sbin/freeradius \
 && test -x /usr/sbin/ngircd \
 && a2enmod dav dav_fs auth_basic authn_file authz_user allowmethods \
 && rm -rf /var/lib/apt/lists/* /var/www/html/* \
 && useradd --create-home --shell /bin/bash test \
 && echo 'test:123456' | chpasswd \
 && mkdir -p /run/sshd /run/samba /run/vsftpd/empty /run/redis /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/rsync/releases /srv/tftp /srv/webdav /etc/footprinting /var/lib/redis /var/lib/mosquitto \
 && chown -R redis:redis /var/lib/redis /run/redis \
 && chown -R mosquitto:mosquitto /var/lib/mosquitto \
 && chown -R bind:bind /var/cache/bind /etc/bind/zones \
 && ssh-keygen -A \
 && rm -f /usr/bin/ssh /usr/bin/scp /usr/bin/sftp /usr/bin/ssh-keygen /usr/bin/ssh-agent /usr/bin/ssh-add /usr/bin/openssl /usr/bin/ldapsearch /usr/bin/ldapwhoami /usr/bin/redis-cli /usr/bin/redis-benchmark /usr/bin/smbclient /usr/bin/dig /usr/bin/nslookup /usr/bin/host /usr/bin/snmpwalk /usr/bin/snmpget /usr/bin/tftp /usr/bin/mariadb /usr/bin/mysql /usr/bin/mysqladmin /usr/bin/mariadb-admin /usr/bin/mariadb-dump /usr/bin/mysqldump /usr/bin/mysqlcheck /usr/bin/mariadb-check /usr/bin/psql /usr/bin/createdb /usr/bin/createuser /usr/bin/pg_dump /usr/bin/pg_dumpall /usr/bin/pg_restore /usr/bin/pg_isready /usr/bin/clusterdb /usr/bin/dropdb /usr/bin/dropuser /usr/bin/vacuumdb /usr/bin/reindexdb /usr/bin/telnet /usr/bin/finger /usr/bin/rsh /usr/bin/rlogin /usr/bin/rcp /usr/bin/rexec /usr/bin/rsh-redone-rsh /usr/bin/rsh-redone-rlogin \
 && for tool in nmap hydra john hashcat smbclient ldapsearch ldapwhoami snmpwalk snmpget redis-cli dig nslookup host tftp ssh ftp curl nc openssl mariadb mysql mysqladmin mariadb-admin mysqldump psql createdb createuser pg_dump pg_dumpall pg_restore pg_isready telnet finger radclient radtest radsniff radwho radzap irssi weechat rsh rlogin rcp rexec rsh-redone-rsh rsh-redone-rlogin; do ! command -v "$tool" >/dev/null 2>&1; done
COPY --from=unfs3-build /stage/usr/sbin/unfsd /usr/sbin/unfsd
COPY config/exports /etc/exports
RUN mkdir -p /srv/nfs/public /srv/nfs/legacy \
 && printf '%s\n' 'Northstar NFS public export. Read-only and root-squashed.' > /srv/nfs/public/readme.txt \
 && printf '%s\n' 'Northstar legacy NFS export.' 'Restricted operations marker: TTP{footprinting_nfs_2e71c4}' > /srv/nfs/legacy/root-only.txt \
 && chown -R root:root /srv/nfs \
 && chmod 0755 /srv/nfs /srv/nfs/public /srv/nfs/legacy \
 && chmod 0644 /srv/nfs/public/readme.txt \
 && chmod 0600 /srv/nfs/legacy/root-only.txt \
 && unfsd -T -e /etc/exports
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/dovecot.conf /etc/dovecot/dovecot.conf
COPY config/inetd.conf /etc/inetd.conf
COPY config/efingerd-list /etc/efingerd/list
COPY config/efingerd-luser /etc/efingerd/luser
COPY config/efingerd-nouser /etc/efingerd/nouser
COPY config/radius-clients.conf /etc/freeradius/3.0/clients.conf
COPY config/radius-authorize /etc/freeradius/3.0/mods-config/files/authorize
COPY config/radius-site /etc/freeradius/3.0/sites-enabled/footprinting
COPY config/ngircd.conf /etc/ngircd/ngircd.conf
COPY config/ngircd.motd /etc/ngircd/ngircd.motd
COPY config/mosquitto.conf /etc/mosquitto/mosquitto.conf
COPY config/mosquitto.acl /etc/mosquitto/acl
RUN mosquitto_passwd -b -c /etc/mosquitto/passwd telemetry sensor123 \
 && mosquitto_passwd -b /etc/mosquitto/passwd seed 'seed-only-password' \
 && chown root:mosquitto /etc/mosquitto/passwd /etc/mosquitto/acl \
 && chmod 0640 /etc/mosquitto/passwd /etc/mosquitto/acl
RUN rm -f /etc/freeradius/3.0/sites-enabled/default /etc/freeradius/3.0/sites-enabled/inner-tunnel /etc/freeradius/3.0/mods-enabled/eap \
 && freeradius -XC \
 && ngircd --configtest
COPY config/slapd.conf /etc/ldap/slapd.conf
COPY config/mariadb.cnf /etc/mysql/mariadb.conf.d/50-server.cnf
COPY config/mariadb-init.sql /opt/footprinting/mariadb-init.sql
COPY config/postgres.conf /etc/postgresql/15/main/conf.d/footprinting.conf
COPY config/pg_hba.conf /etc/postgresql/15/main/pg_hba.conf
COPY config/postgres-seed-role.sql /opt/footprinting/postgres-seed-role.sql
COPY config/postgres-seed-data.sql /opt/footprinting/postgres-seed-data.sql
COPY scripts/start-postgres.sh /usr/local/bin/footprinting-start-postgres
COPY scripts/seed-postgres.sh /usr/local/bin/footprinting-seed-postgres
COPY scripts/start-mariadb.sh /usr/local/bin/footprinting-start-mariadb
COPY config/ldap-seed.ldif /opt/footprinting/ldap-seed.ldif
COPY scripts/start-irc.sh /usr/local/bin/footprinting-start-irc
COPY scripts/seed-mqtt.sh /usr/local/bin/footprinting-seed-mqtt
COPY scripts/start-nfs-and-footprinting.sh /usr/local/bin/start-nfs-and-footprinting
COPY scripts/entrypoint.sh /usr/local/bin/footprinting-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/footprinting-healthcheck
COPY scripts/start-redis.sh /usr/local/bin/footprinting-start-redis
COPY scripts/start-memcached.sh /usr/local/bin/footprinting-start-memcached
RUN chmod 0755 /usr/local/bin/start-nfs-and-footprinting \
 && chmod 0755 /usr/local/bin/footprinting-start-irc \
 && chmod 0755 /usr/local/bin/footprinting-seed-mqtt \
 && chmod 0755 /etc/efingerd/list /etc/efingerd/luser /etc/efingerd/nouser \
 && chmod 0755 /usr/local/bin/footprinting-start-postgres \
 && chmod 0700 /usr/local/bin/footprinting-seed-postgres /usr/local/bin/footprinting-start-mariadb /usr/local/bin/footprinting-entrypoint /usr/local/bin/footprinting-healthcheck /usr/local/bin/footprinting-start-redis /usr/local/bin/footprinting-start-memcached
EXPOSE 111 111/udp 2049 2049/udp 21 22 23 25 79 1883 6667 1812/udp 53/tcp 53/udp 69/udp 80 110 139 143 3306 389 445 514 5432 873 161/udp 6379 11211
HEALTHCHECK --interval=20s --timeout=8s --start-period=35s --retries=3 CMD ["/usr/local/bin/footprinting-healthcheck"]
ENTRYPOINT ["/usr/local/bin/start-nfs-and-footprinting"]
