# Original Cronos: Ubuntu 16.04 / Apache 2.4.18 / BIND 9.10 / PHP/MySQL 5.7.
# Modern Ubuntu/PHP/Laravel are used here. Source-confirmed SQL and command
# injection plus real root cron writable-artisan permissions are retained.
FROM ubuntu:24.04 AS laravel-build
ENV DEBIAN_FRONTEND=noninteractive COMPOSER_ALLOW_SUPERUSER=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git unzip php-cli php-common php-mbstring php-xml php-zip \
    php-curl php-mysql php-bcmath && rm -rf /var/lib/apt/lists/*
COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer
RUN composer create-project 'laravel/laravel:^13.0' /app \
    --no-dev --prefer-dist --no-interaction --no-progress --no-scripts \
 && cd /app && composer dump-autoload --no-dev --classmap-authoritative --no-scripts \
 && rm -rf .git .github tests

FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-php php-cli php-common php-mbstring php-xml \
    php-zip php-curl php-mysql php-bcmath \
    mariadb-server mariadb-client bind9 bind9-utils dnsutils cron \
    iputils-ping traceroute openssh-server curl netcat-openbsd \
    ca-certificates \
 && a2enmod rewrite \
 && rm -rf /var/lib/apt/lists/* /var/www/html \
 && useradd -m -d /home/noulis -s /bin/bash noulis \
 && mkdir -p /run/sshd /run/mysqld /var/www/admin /var/www/landing \
              /var/www/laravel /etc/cronos /etc/bind/zones
COPY --from=laravel-build /app/ /var/www/laravel/
# Recreate the original minimal Cronos/Laravel landing page without replacing Laravel itself.
COPY site/laravel/welcome.blade.php /var/www/laravel/resources/views/welcome.blade.php
COPY site/laravel/cronos.css /var/www/laravel/public/cronos.css
COPY site/default.html /var/www/landing/index.html
COPY site/admin/ /var/www/admin/
COPY apache/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY apache/admin.conf /etc/apache2/sites-available/cronos-admin.conf
COPY apache/laravel.conf /etc/apache2/sites-available/cronos-laravel.conf
COPY scripts/entrypoint.sh /usr/local/bin/cronos-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/cronos-healthcheck
COPY scripts/setup-dns.sh /usr/local/bin/cronos-setup-dns
COPY flags/dns.txt /etc/cronos/dns.flag
COPY flags/sql.txt /etc/cronos/sql.flag
COPY flags/user.txt /home/noulis/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    a2ensite cronos-admin cronos-laravel; \
    cp /var/www/laravel/.env.example /var/www/laravel/.env; \
    sed -i 's/^APP_ENV=.*/APP_ENV=local/; s/^APP_DEBUG=.*/APP_DEBUG=false/; s/^LOG_CHANNEL=.*/LOG_CHANNEL=stderr/; s/^SESSION_DRIVER=.*/SESSION_DRIVER=file/; s/^QUEUE_CONNECTION=.*/QUEUE_CONNECTION=sync/; s/^CACHE_STORE=.*/CACHE_STORE=file/' /var/www/laravel/.env; \
    mkdir -p /var/www/laravel/storage/framework/sessions /var/www/laravel/storage/framework/cache/data /var/www/laravel/storage/framework/views; \
    cd /var/www/laravel && php artisan key:generate --force && php artisan --version; \
    chown -R www-data:www-data /var/www/laravel/storage /var/www/laravel/bootstrap/cache; \
    chown www-data:www-data /var/www/laravel/artisan; \
    chmod 0755 /var/www/laravel/artisan; \
    chmod 0755 /home/noulis; \
    chown root:www-data /home/noulis/user.txt; chmod 0640 /home/noulis/user.txt; \
    su -s /bin/sh -c 'test -r /home/noulis/user.txt' www-data; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    chmod 0600 /etc/cronos/dns.flag /etc/cronos/sql.flag; \
    chmod 0755 /usr/local/bin/cronos-entrypoint /usr/local/bin/cronos-setup-dns /usr/local/bin/cronos-healthcheck; \
    printf '\n* * * * * root /usr/bin/php /var/www/laravel/artisan schedule:run >> /dev/null 2>&1\n' >> /etc/crontab; \
    apache2ctl -t; php -l /var/www/admin/index.php; php -l /var/www/admin/welcome.php; \
    test "$(stat -c %U /var/www/laravel/artisan)" = www-data
EXPOSE 22 53/tcp 53/udp 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=60s --retries=3 CMD ["/usr/local/bin/cronos-healthcheck"]
ENTRYPOINT ["/usr/local/bin/cronos-entrypoint"]
