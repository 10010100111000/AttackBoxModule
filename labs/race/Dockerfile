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

FROM debian:bookworm-slim AS curl-build
ARG CURL_VERSION=7.88.1

RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential ca-certificates curl pkg-config libssl-dev libssh2-1-dev zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp
RUN curl -fsSLO "https://curl.se/download/curl-${CURL_VERSION}.tar.xz" \
 && echo "1dae31b2a7c1fe269de99c0c31bb488346aab3459b5ffca909d6938249ae415f  curl-${CURL_VERSION}.tar.xz" | sha256sum -c - \
 && tar -xf "curl-${CURL_VERSION}.tar.xz" \
 && cd "curl-${CURL_VERSION}" \
 && curl_cv_writable_argv=no ./configure --prefix=/usr/local --with-openssl --with-libssh2 --disable-shared --enable-static --without-brotli --without-zstd --without-libpsl --without-nghttp2 --without-librtmp --without-libidn2 --without-ldap --disable-manual \
 && make -j"$(nproc)" \
 && make install

FROM php:8.1-apache-bookworm AS runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2-utils bash ca-certificates cron libssh2-1 libssl3 zlib1g libpng-dev \
      libxml2-dev libonig-dev libzip-dev openssh-server procps supervisor \
 && docker-php-ext-install -j"$(nproc)" dom gd mbstring simplexml xml zip \
 && a2enmod rewrite headers \
 && mkdir -p /run/sshd /var/run/sshd /var/log/race /var/www/html/racers/backup \
      /usr/local/share/race-scripts /root/conf \
 && rm -rf /var/lib/apt/lists/*

COPY --from=curl-build /usr/local/bin/curl /usr/local/bin/curl
COPY --from=grav-fetch /tmp/grav/grav-admin/ /var/www/html/racers/
COPY site-root/index.php /var/www/html/index.php
COPY site-data/user/accounts/ /var/www/html/racers/user/accounts/
COPY site-data/user/config/ /var/www/html/racers/user/config/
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
COPY config/secure-cron-runner.env /root/conf/secure-cron-runner.env
COPY flags/user.txt /opt/race-flags/user.txt
COPY flags/root.txt /opt/race-flags/root.txt
COPY tests/smoke.sh /opt/race-tests/smoke.sh
COPY tests/check-backups.sh /opt/race-tests/check-backups.sh
COPY tests/rce.sh /opt/race-tests/rce.sh
COPY tests/toctou.sh /opt/race-tests/toctou.sh
COPY tests/web-flow.sh /opt/race-tests/web-flow.sh

RUN set -eux; \
    a2dissite 000-default; \
    a2ensite racers; \
    groupadd --gid 1002 racers; \
    useradd --uid 1001 --create-home --shell /bin/bash max; \
    usermod -aG racers max; \
    echo 'max:ruxai0GaemaS1Rah' | chpasswd; \
    mkdir -p /home/max/bin /usr/local/share/race-scripts/backup /var/www/html/sysinfo; \
    ln -s /usr/local/share/race-scripts /home/max/race-scripts; \
    install -o root -g max -m 0640 /opt/race-flags/user.txt /home/max/user.txt; \
    install -o root -g root -m 0600 /opt/race-flags/root.txt /root/root.txt; \
    cp /usr/local/share/race-scripts/offsite-backup.sh /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chown root:racers /usr/local/share/race-scripts /usr/local/share/race-scripts/backup /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chmod 2775 /usr/local/share/race-scripts; \
    chmod 2755 /usr/local/share/race-scripts/backup; \
    chmod 0755 /usr/local/share/race-scripts/offsite-backup.sh /usr/local/bin/secure-cron-runner.sh; \
    chown root:root /usr/local/share/race-scripts/offsite-backup.sh /usr/local/bin/secure-cron-runner.sh /root/conf/secure-cron-runner.env; \
    chmod 0600 /root/conf/secure-cron-runner.env; \
    chmod 0644 /etc/cron.d/race-backup; \
    cp /var/www/html/sysinfo/phpsysinfo.ini.new /var/www/html/sysinfo/phpsysinfo.ini; \
    sed -i 's/^PLUGINS=false$/PLUGINS="PS"/' /var/www/html/sysinfo/phpsysinfo.ini; \
    htpasswd -bc /etc/apache2/race-sysinfo.htpasswd admin admin; \
    chown -R www-data:www-data /var/www/html/racers /var/www/html/sysinfo; \
    chmod 0755 /usr/local/bin/race-entrypoint /usr/local/bin/race-healthcheck; \
    ldd /usr/local/bin/curl | tee /tmp/race-curl-ldd.txt; \
    ! grep -q 'not found' /tmp/race-curl-ldd.txt; \
    curl --version | grep -q 'sftp'; \
    php -m | grep -qi '^gd    php -m | grep -qi '^zip$'; \
    php -m | grep -qi '^dom$'; \
    php -m | grep -qi '^SimpleXML$'; \
    php -m | grep -qi '^curl$'; \
    grep -q "define('GRAV_VERSION', '1.7.43')" /var/www/html/racers/system/defines.php; \
    test -f /var/www/html/racers/user/plugins/login/login.php; \
    test -f /var/www/html/racers/user/accounts/admin.yaml; \
    test -f /var/www/html/racers/user/accounts/backup.yaml; \
    test -f /var/www/html/racers/user/accounts/patrick.yaml; \
    test -f /var/www/html/racers/user/config/plugins/email.yaml; \
    test -f /var/www/html/racers/user/config/plugins/login.yaml; \
    php -r '$y=file_get_contents("/var/www/html/racers/user/accounts/backup.yaml"); preg_match("/^hashed_password:\\s*[\\x27\\x22]?([^\\x27\\x22\\s]+)/m", $y, $m); if (!isset($m[1]) || !password_verify("Wedobackupswithsecur3password5.Noonecanhackus!", $m[1])) { fwrite(STDERR, "backup Grav password hash mismatch\n"); exit(1); }'; \
    test "$(id -nG max)" = 'max racers'; \
    test "$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)" = "d15804b944b40ca8540d37ed6bd80906"

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
; \
    php -m | grep -qi '^zip$'; \
    php -m | grep -qi '^dom$'; \
    php -m | grep -qi '^SimpleXML$'; \
    php -m | grep -qi '^curl$'; \
    grep -q "define('GRAV_VERSION', '1.7.43')" /var/www/html/racers/system/defines.php; \
    test -f /var/www/html/racers/user/plugins/login/login.php; \
    test -f /var/www/html/racers/user/accounts/admin.yaml; \
    test -f /var/www/html/racers/user/accounts/backup.yaml; \
    test -f /var/www/html/racers/user/accounts/patrick.yaml; \
    test -f /var/www/html/racers/user/config/plugins/email.yaml; \
    test -f /var/www/html/racers/user/config/plugins/login.yaml; \
    php -r '$y=file_get_contents("/var/www/html/racers/user/accounts/backup.yaml"); preg_match("/^hashed_password:\\s*[\\x27\\x22]?([^\\x27\\x22\\s]+)/m", $y, $m); if (!isset($m[1]) || !password_verify("Wedobackupswithsecur3password5.Noonecanhackus!", $m[1])) { fwrite(STDERR, "backup Grav password hash mismatch\n"); exit(1); }'; \
    test "$(id -nG max)" = 'max racers'; \
    test "$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)" = "d15804b944b40ca8540d37ed6bd80906"

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
