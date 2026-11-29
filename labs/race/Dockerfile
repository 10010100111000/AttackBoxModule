# syntax=docker/dockerfile:1.7
FROM debian:bookworm-slim AS grav-fetch
ARG GRAV_VERSION=1.7.43
ARG PHPSYSINFO_VERSION=3.3.4
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp/src
RUN curl -fsSLo grav-admin.zip "https://github.com/getgrav/grav/releases/download/${GRAV_VERSION}/grav-admin-v${GRAV_VERSION}.zip" \
 && unzip -q grav-admin.zip -d /tmp/grav \
 && test -f /tmp/grav/grav-admin/index.php \
 && curl -fsSLo phpsysinfo.zip "https://github.com/phpsysinfo/phpsysinfo/archive/refs/tags/v${PHPSYSINFO_VERSION}.zip" \
 && unzip -q phpsysinfo.zip -d /tmp/phpsysinfo \
 && test -d "/tmp/phpsysinfo/phpsysinfo-${PHPSYSINFO_VERSION}"

FROM php:8.1-apache-bookworm AS runtime
ENV APACHE_DOCUMENT_ROOT=/var/www/html
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2-utils bash ca-certificates cron curl libcurl4-openssl-dev libpng-dev libxml2-dev libonig-dev libzip-dev openssh-server procps supervisor sudo \
 && docker-php-ext-install -j"$(nproc)" curl dom gd mbstring simplexml xml zip \
 && a2enmod rewrite headers \
 && sed -ri 's!/var/www/html!/var/www/html!g' /etc/apache2/sites-available/000-default.conf \
 && mkdir -p /run/sshd /var/run/sshd /var/log/race /var/www/html/racers \
 && rm -rf /var/lib/apt/lists/*

COPY --from=grav-fetch /tmp/grav/grav-admin/ /var/www/html/racers/
COPY site-root/index.php /var/www/html/index.php
COPY --from=grav-fetch /tmp/phpsysinfo/phpsysinfo-3.3.4/ /var/www/html/sysinfo/

COPY config/apache-racers.conf /etc/apache2/sites-available/racers.conf
COPY config/php.ini /usr/local/etc/php/conf.d/race.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/race.conf
COPY scripts/entrypoint.sh /usr/local/bin/race-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/race-healthcheck
COPY scripts/offsite-backup.sh /usr/local/share/race-scripts/offsite-backup.sh
COPY scripts/secure-cron-runner.sh /usr/local/bin/secure-cron-runner.sh
COPY config/race-cron /etc/cron.d/race-backup

RUN set -eux; \
    a2dissite 000-default; a2ensite racers; \
    groupadd --system racers; \
    useradd --create-home --shell /bin/bash max; \
    echo 'max:ruxai0GaemaS1Rah' | chpasswd; \
    usermod -aG racers max; \
    mkdir -p /var/www/html/racers/backup /var/www/html/sysinfo /usr/local/share/race-scripts/backup /root/conf; \
    install -o root -g root -m 0644 /dev/null /root/conf/secure-cron-runner.env; \
    printf '%s\\n' 'OFFSITE_USER=backup' 'OFFSITE_PASS=Wedobackupswithsecur3password5.Noonecanhackus!' > /root/conf/secure-cron-runner.env; \
    chmod 0600 /root/conf/secure-cron-runner.env; \
    printf '%s\\n' '192.0.2.1 offsite-backup.race.vl' >> /etc/hosts; \
    cp /usr/local/share/race-scripts/offsite-backup.sh /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chmod 0755 /usr/local/share/race-scripts/offsite-backup.sh /usr/local/bin/secure-cron-runner.sh; \
    chown root:racers /usr/local/share/race-scripts /usr/local/share/race-scripts/backup /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chmod 2775 /usr/local/share/race-scripts; \
    chmod 2755 /usr/local/share/race-scripts/backup; \
    sed -i "s/REPLACE_WITH_BUILD_GENERATED_MD5/$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)/" /usr/local/bin/secure-cron-runner.sh; \
    chmod 0644 /etc/cron.d/race-backup; \
    cp /var/www/html/sysinfo/phpsysinfo.ini.new /var/www/html/sysinfo/phpsysinfo.ini; \
    sed -i 's/^PLUGINS=false$/PLUGINS="PS"/' /var/www/html/sysinfo/phpsysinfo.ini; \
    htpasswd -bc /etc/apache2/race-sysinfo.htpasswd admin admin; \
    chown -R www-data:www-data /var/www/html/racers /var/www/html/sysinfo; \
    chmod 0755 /usr/local/bin/race-entrypoint /usr/local/bin/race-healthcheck; \
    chmod 0755 /var/www/html/racers; \
    php -m | grep -qi '^gd

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
; php -m | grep -qi '^zip

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
; php -m | grep -qi '^dom

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
; php -m | grep -qi '^SimpleXML

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]


EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
