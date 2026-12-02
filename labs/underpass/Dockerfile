# Actual historical daloRADIUS 2.2 beta source, never main/latest.
FROM ubuntu:22.04 AS source
ARG DEBIAN_FRONTEND=noninteractive
ARG DALORADIUS_COMMIT=2777cb880aa738d0efcc6d4c0b1d6483cdcede6a
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git \
 && git clone https://github.com/lirantal/daloradius.git /src \
 && cd /src && git checkout --detach "$DALORADIUS_COMMIT" \
 && test "$(git rev-parse HEAD)" = "$DALORADIUS_COMMIT" \
 && grep -F "'2.2 beta'" app/common/includes/version.php
FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
 apache2 libapache2-mod-php php-cli php-mysql php-mbstring php-xml php-gd php-curl php-db \
 mariadb-server mariadb-client openssh-server sudo snmpd snmp mosh curl netcat-openbsd \
 ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -s /bin/bash svcMosh \
 && echo 'svcMosh:underwaterfriends' | chpasswd \
 && mkdir -p /run/sshd /run/mysqld /var/www/html/daloradius /var/www/daloradius/var/log \
 && echo 'svcMosh ALL=(ALL) NOPASSWD: /usr/bin/mosh-server' > /etc/sudoers.d/underpass-mosh \
 && chmod 0440 /etc/sudoers.d/underpass-mosh \
 && visudo -cf /etc/sudoers.d/underpass-mosh
COPY --from=source /src/app/ /var/www/html/daloradius/app/
COPY --from=source /src/contrib/db/fr3-mariadb-freeradius.sql /opt/underpass/freeradius.sql
COPY --from=source /src/contrib/db/mariadb-daloradius.sql /opt/underpass/daloradius.sql
COPY --from=source /src/LICENSE /usr/share/doc/underpass-daloradius/LICENSE
RUN cp /var/www/html/daloradius/app/common/includes/daloradius.conf.php.sample /var/www/html/daloradius/app/common/includes/daloradius.conf.php \
 && sed -i '/^else if ( !function_exists("__autoload") ) {/,/^}/d' /var/www/html/daloradius/app/users/notifications/dompdf/include/autoload.inc.php \
 && mkdir -p /var/www/html/daloradius/app/common/library/htmlpurifier/HTMLPurifier/DefinitionCache/Serializer \
 && chown -R www-data:www-data /var/www/html/daloradius/app/common/library/htmlpurifier/HTMLPurifier/DefinitionCache/Serializer \
 && test -s /var/www/html/index.html \
 && chown -R www-data:www-data /var/www/daloradius/var
COPY config/snmpd.conf /etc/snmp/snmpd.conf
COPY scripts/entrypoint.sh /usr/local/bin/underpass-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/underpass-healthcheck
COPY flags/user.txt /home/svcMosh/user.txt
COPY flags/root.txt /root/root.txt
RUN chmod 0755 /usr/local/bin/underpass-entrypoint /usr/local/bin/underpass-healthcheck \
 && chown svcMosh:svcMosh /home/svcMosh/user.txt && chmod 0400 /home/svcMosh/user.txt \
 && chown root:root /root/root.txt && chmod 0600 /root/root.txt \
 && apache2ctl -t && php -l /var/www/html/daloradius/app/operators/dologin.php
EXPOSE 22/tcp 80/tcp 161/udp 60000-61000/udp
HEALTHCHECK --interval=20s --timeout=8s --start-period=70s --retries=3 CMD ["/usr/local/bin/underpass-healthcheck"]
ENTRYPOINT ["/usr/local/bin/underpass-entrypoint"]
