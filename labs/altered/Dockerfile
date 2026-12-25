# syntax=docker/dockerfile:1.7

# Docker variant: reproduce the UHC web application only.
# It uses the host kernel and includes no SSH, PAM module or kernel exploit.
FROM --platform=linux/amd64 composer:2.2.24 AS composer-bin

FROM --platform=linux/amd64 ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive

ARG MYSQL_VERSION=8.0.28-0ubuntu0.20.04.3
ARG MYSQL_MIRROR=https://mirrors.aliyun.com/trisquel/pool/main/m/mysql-8.0

RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*; \
    printf '%s\n' \
      'deb http://archive.ubuntu.com/ubuntu focal main restricted universe multiverse' \
      'deb http://archive.ubuntu.com/ubuntu focal-updates main restricted universe multiverse' \
      'deb http://security.ubuntu.com/ubuntu focal-security main restricted universe multiverse' \
      > /etc/apt/sources.list; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; \
    chmod 0755 /usr/sbin/policy-rc.d; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      nginx supervisor \
      php7.4-cli php7.4-fpm php7.4-mysql php7.4-mbstring php7.4-xml \
      php7.4-curl php7.4-zip php7.4-bcmath php7.4-gd php7.4-opcache \
      curl ca-certificates unzip util-linux \
      mysql-common libaio1 libmecab2 libnuma1 \
      libevent-core-2.1-7 libevent-pthreads-2.1-7 libedit2 perl psmisc; \
    mkdir -p /tmp/mysql-debs; \
    cd /tmp/mysql-debs; \
    for package in \
      libmysqlclient21 \
      mysql-client-core-8.0 \
      mysql-client-8.0 \
      mysql-server-core-8.0 \
      mysql-server-8.0; do \
      file="$package"_"$MYSQL_VERSION"_amd64.deb; \
      curl -fL --retry 4 --connect-timeout 20 "$MYSQL_MIRROR/$file" -o "$file"; \
    done; \
    apt-get install -y --no-install-recommends ./*.deb; \
    apt-mark hold libmysqlclient21 mysql-client-core-8.0 mysql-client-8.0 \
      mysql-server-core-8.0 mysql-server-8.0; \
    test "$(dpkg-query -W -f='${Version}' mysql-server-8.0)" = "$MYSQL_VERSION"; \
    test "$(dpkg-query -W -f='${Version}' mysql-server-core-8.0)" = "$MYSQL_VERSION"; \
    test "$(dpkg-query -W -f='${Version}' mysql-client-8.0)" = "$MYSQL_VERSION"; \
    mysql --version | grep -q '8.0.28'; \
    mysqld --version | grep -q '8.0.28'; \
    rm -f /usr/sbin/policy-rc.d; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/* /tmp/mysql-debs

COPY --from=composer-bin /usr/bin/composer /usr/local/bin/composer

COPY app/ /srv/altered/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/mysql.cnf /etc/mysql/mysql.conf.d/99-altered.cnf
COPY config/php-fpm-pool.conf /etc/php/7.4/fpm/pool.d/www.conf
COPY config/supervisord.conf /etc/supervisor/conf.d/altered.conf
COPY scripts/altered-setup.sh /usr/local/sbin/altered-setup
COPY scripts/entrypoint.sh /usr/local/bin/altered-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/altered-healthcheck
COPY flags/web.txt /var/lib/altered/web.txt

RUN set -eux; \
    usermod -a -G www-data mysql; \
    mkdir -p /run/php /run/mysqld /var/lib/altered \
      /srv/altered/storage/framework/cache/data \
      /srv/altered/storage/framework/sessions \
      /srv/altered/storage/framework/views \
      /srv/altered/storage/logs \
      /srv/altered/bootstrap/cache; \
    chown -R mysql:mysql /var/lib/mysql; \
    chown mysql:mysql /run/mysqld; \
    chown www-data:www-data /run/php; \
    chown root:www-data /var/lib/altered/web.txt; \
    chmod 0440 /var/lib/altered/web.txt; \
    cp /srv/altered/.env.example /srv/altered/.env; \
    cd /srv/altered; \
    COMPOSER_ALLOW_SUPERUSER=1 composer install \
      --no-dev --no-interaction --no-progress --prefer-dist \
      --optimize-autoloader --no-scripts; \
    chown -R root:www-data /srv/altered; \
    find /srv/altered -type d -exec chmod 0750 {} \;; \
    find /srv/altered -type f -exec chmod 0640 {} \;; \
    chown -R www-data:www-data /srv/altered/storage /srv/altered/bootstrap/cache; \
    chmod -R 0775 /srv/altered/storage /srv/altered/bootstrap/cache; \
    chown root:www-data /srv/altered/public; \
    chmod 2775 /srv/altered/public; \
    chown root:www-data /srv/altered/public/css /srv/altered/public/js; \
    chmod 0755 /srv/altered/public/css /srv/altered/public/js; \
    runuser -u www-data -- test -r /var/lib/altered/web.txt; \
    runuser -u mysql -- test -r /var/lib/altered/web.txt; \
    runuser -u mysql -- test -r /srv/altered/.env; \
    runuser -u www-data -- test -r /srv/altered/.env; \
    runuser -u mysql -- test -w /srv/altered/public; \
    runuser -u www-data -- test -w /srv/altered/storage; \
    chmod 0755 /usr/local/sbin/altered-setup \
      /usr/local/bin/altered-entrypoint /usr/local/bin/altered-healthcheck; \
    rm -f /etc/nginx/sites-enabled/default; \
    ln -s /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default; \
    mkdir -p /run/supervisor; \
    nginx -t; \
    php-fpm7.4 -t; \
    php -v | head -n 1 | grep -q 'PHP 7.4.3'; \
    nginx -v 2>&1 | grep -q 'nginx/1.18.0'; \
    php artisan --version | grep -q '8.83.1'; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /tmp/* /var/tmp/*

EXPOSE 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=8s --start-period=120s --retries=8 \
  CMD ["/usr/local/bin/altered-healthcheck"]
ENTRYPOINT ["/usr/local/bin/altered-entrypoint"]
