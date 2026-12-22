# syntax=docker/dockerfile:1.7
FROM php:7.4.33-apache-bullseye
# Single-container reconstruction: Apache/PHP, PostgreSQL, SSH and cron.

ENV DEBIAN_FRONTEND=noninteractive TZ=UTC
RUN set -eux; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20240211T000000Z/ bullseye main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20240211T000000Z/ bullseye-security main' \
      > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      postgresql-13 postgresql-client-13 libpq-dev openssh-server cron openssl ssl-cert ca-certificates \
      curl procps iproute2 netcat-openbsd; \
    docker-php-ext-install pgsql pdo_pgsql; \
    a2enmod ssl rewrite headers; \
    printf '%s\n' 'allow_url_fopen=1' > /usr/local/etc/php/conf.d/broscience.ini; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    rm -f /etc/ssh/ssh_host_* /etc/apt/apt.conf.d/99snapshot

RUN set -eux; \
    groupadd --gid 1000 bill; \
    useradd --uid 1000 --gid 1000 --create-home --home-dir /home/bill --shell /bin/bash bill; \
    echo 'bill:$6$broLabSalt2026$15hwW1SfcSWTGe2AHXJF9xKBf3GLloL0qTKNyNDYH8FVDKoadl7vB.fOiN8goiSaoCCuldpTJaAHg5F2.4Da70' | chpasswd -e; \
    install -d -o bill -g bill -m 0750 /home/bill/Certs; \
    for d in Desktop Documents Downloads Music Pictures Public Templates Videos; do install -d -o bill -g bill -m 0755 "/home/bill/$d"; done; \
    install -d -o root -g root -m 0755 /run/sshd /opt/broscience; \
    install -d -o root -g root -m 0700 /opt/broscience/flags; \
    install -d -o www-data -g www-data -m 0775 /var/www/html /var/www/html/images /var/www/html/styles

COPY app/ /var/www/html/
COPY config/apache-ssl.conf /etc/apache2/sites-available/broscience.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/bin/broscience-entrypoint
COPY scripts/renew_cert.sh /opt/renew_cert.sh
COPY scripts/cron.sh /root/cron.sh
COPY scripts/webappreset.sh /root/webappreset.sh
COPY sql/seed.sql /opt/broscience/seed.sql
COPY flags/web.txt /opt/broscience/flags/web.txt
COPY flags/user.txt /home/bill/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    base64 -d /var/www/html/images/bench.png.b64 > /var/www/html/images/bench.png; \
    rm -f /var/www/html/images/bench.png.b64; \
    a2dissite 000-default default-ssl; \
    a2ensite broscience; \
    chown root:root /opt/renew_cert.sh /root/cron.sh /root/webappreset.sh /root/root.txt; \
    chmod 0755 /usr/local/bin/broscience-entrypoint /opt/renew_cert.sh /root/cron.sh /root/webappreset.sh; \
    chmod 0600 /root/root.txt /home/bill/user.txt; \
    chown bill:bill /home/bill/user.txt; \
    chmod 0640 /opt/broscience/flags/web.txt; \
    chown root:root /opt/broscience/flags/web.txt; \
    chown -R root:root /var/www/html; \
    chown www-data:www-data /var/www/html /var/www/html/images; \
    chmod 0775 /var/www/html /var/www/html/images; \
    chmod -R a+rX /var/www/html; \
    php -r 'if (!extension_loaded("pgsql") || !extension_loaded("pdo_pgsql") || ini_get("allow_url_fopen") != "1") exit(1);'; \
    apache2ctl configtest

EXPOSE 22 80 443
HEALTHCHECK --interval=15s --timeout=6s --start-period=90s --retries=10 CMD bash -ec 'curl -kfsS --resolve broscience.trytopwn.test:443:127.0.0.1 https://broscience.trytopwn.test/health.php | grep -qx ok && pg_isready -h 127.0.0.1 -p 5432 && pgrep -x sshd >/dev/null && pgrep -x cron >/dev/null'
ENTRYPOINT ["/usr/local/bin/broscience-entrypoint"]
