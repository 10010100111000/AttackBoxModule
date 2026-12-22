# syntax=docker/dockerfile:1.7
FROM php:7.4.33-apache-bullseye

ENV DEBIAN_FRONTEND=noninteractive TZ=UTC
RUN set -eux; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20240211T000000Z/ bullseye main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20240211T000000Z/ bullseye-security main' \
      > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      postgresql postgresql-client openssh-server cron openssl ca-certificates \
      curl procps iproute2 netcat-openbsd; \
    docker-php-ext-install pgsql pdo_pgsql; \
    a2enmod ssl rewrite headers; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    rm -f /etc/ssh/ssh_host_*; \
    rm -f /etc/apt/apt.conf.d/99snapshot

RUN set -eux; \
    groupadd --gid 1000 bill; \
    useradd --uid 1000 --gid 1000 --create-home --home-dir /home/bill --shell /bin/bash bill; \
    install -d -o root -g root -m 0755 /run/sshd /run/postgresql; \
    install -d -o bill -g bill -m 0750 /home/bill/Certs; \
    install -d -o bill -g bill -m 0755 /home/bill/Documents /home/bill/Desktop /home/bill/Downloads /home/bill/Music /home/bill/Pictures /home/bill/Public /home/bill/Templates /home/bill/Videos; \
    install -d -o root -g root -m 0750 /opt/broscience; \
    install -d -o root -g root -m 0755 /var/lib/broscience; \
    install -d -o www-data -g www-data -m 0775 /var/www/html/images; \
    install -d -o www-data -g www-data -m 0775 /var/www/html/styles; \
    install -d -o root -g root -m 0700 /var/lib/broscience/flags

COPY app/ /var/www/html/
COPY config/apache-ssl.conf /etc/apache2/sites-available/broscience-ssl.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/bin/broscience-entrypoint
COPY scripts/renew_cert.sh /opt/renew_cert.sh
COPY scripts/cron.sh /root/cron.sh
COPY sql/seed.sql /opt/broscience/seed.sql
COPY flags/ /opt/broscience/flags/

RUN set -eux; \
    a2dissite 000-default default-ssl; \
    a2ensite broscience-ssl; \
    chmod 0755 /usr/local/bin/broscience-entrypoint /opt/renew_cert.sh /root/cron.sh; \
    chown root:root /opt/renew_cert.sh /root/cron.sh; \
    chmod 0640 /opt/broscience/flags/*.txt; \
    chown root:root /opt/broscience/flags/*.txt; \
    chown -R root:root /var/www/html; \
    chown -R www-data:www-data /var/www/html/images; \
    chmod -R a+rX /var/www/html; \
    chmod 0775 /var/www/html/images; \
    php -r 'if (!extension_loaded("pgsql") || !extension_loaded("pdo_pgsql")) exit(1);'; \
    apache2ctl configtest

EXPOSE 22 80 443
HEALTHCHECK --interval=15s --timeout=6s --start-period=120s --retries=10 CMD bash -ec 'curl -fsS -H "Host: broscience.trytopwn.test" http://127.0.0.1/health.php | grep -qx ok && curl -kfsS --resolve broscience.trytopwn.test:443:127.0.0.1 https://broscience.trytopwn.test/ >/dev/null && pg_isready -h 127.0.0.1 -p 5432 && pgrep -x sshd >/dev/null && pgrep -x cron >/dev/null'
ENTRYPOINT ["/usr/local/bin/broscience-entrypoint"]
