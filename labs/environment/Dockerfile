# Build the real Laravel application and its pinned vulnerable dependencies.
FROM composer:2.8 AS app-build
RUN apt-get update \
 && apt-get install -y --no-install-recommends libsqlite3-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" pdo_sqlite sqlite3 exif gd \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /var/www/app
RUN composer create-project --prefer-dist --no-interaction --no-install laravel/laravel /var/www/app 11.3.0
COPY app/ /var/www/app/
RUN cp .env.example .env \
 && composer update --no-dev --no-interaction --prefer-dist --no-progress --optimize-autoloader \
 && php artisan key:generate --force

# Runtime: Debian 12, Nginx edge, Apache application server and PHP-FPM.
FROM php:8.2.28-fpm-bookworm AS runtime
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 nginx supervisor openssh-server sudo passwd gnupg sqlite3 curl ca-certificates \
      libsqlite3-dev libzip-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
      libonig-dev libxml2-dev \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" pdo_sqlite sqlite3 exif gd mbstring zip \
 && a2enmod rewrite proxy proxy_fcgi headers setenvif mime \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /usr/share/doc/* /usr/share/man/*

WORKDIR /var/www/app
COPY --from=app-build /var/www/app /var/www/app
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/apache.conf /etc/apache2/sites-available/000-default.conf
COPY config/apache-ports.conf /etc/apache2/ports.conf
COPY config/php.ini /usr/local/etc/php/conf.d/zz-environment.ini
COPY config/php-fpm-pool.conf /usr/local/etc/php-fpm.d/www.conf
COPY config/sshd_config /etc/ssh/sshd_config.d/60-environment.conf
COPY config/supervisord.conf /etc/supervisor/conf.d/environment.conf
COPY scripts/entrypoint.sh /usr/local/bin/environment-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/environment-healthcheck
COPY scripts/systeminfo /usr/bin/systeminfo
COPY flags/web.txt /var/lib/environment/web.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    mkdir -p /run/sshd /var/lib/environment; \
    useradd --create-home --home-dir /home/hish --shell /bin/bash hish; \
    echo 'hish:marineSPm@ster!!' | chpasswd; \
    mkdir -p /home/hish/.gnupg /home/hish/backup; \
    chown hish:hish /home/hish; \
    chmod 0755 /home/hish
COPY flags/user.txt /home/hish/user.txt

RUN set -eux; \
    chmod 0640 /var/lib/environment/web.txt; \
    chown root:www-data /var/lib/environment/web.txt; \
    chmod 0600 /home/hish/user.txt /root/root.txt; \
    chown hish:hish /home/hish/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0755 /usr/local/bin/environment-entrypoint /usr/local/bin/environment-healthcheck /usr/bin/systeminfo; \
    chmod 0644 /etc/ssh/sshd_config.d/60-environment.conf; \
    printf '%s\n' 'Defaults:hish env_keep += "ENV BASH_ENV"' 'hish ALL=(ALL) /usr/bin/systeminfo' > /etc/sudoers.d/hish-systeminfo; \
    chmod 0440 /etc/sudoers.d/hish-systeminfo; \
    visudo -cf /etc/sudoers; \
    mkdir -p /tmp/environment-gnupg; chmod 0700 /tmp/environment-gnupg; \
    gpg --batch --homedir /tmp/environment-gnupg --pinentry-mode loopback --passphrase '' \
      --quick-generate-key 'Hish Environment <hish@environment.test>' rsa2048 default 0; \
    printf '%s\n' 'ENVIRONMENT_ACCOUNT=hish' 'ENVIRONMENT_PASSWORD=marineSPm@ster!!' \
      | gpg --batch --homedir /tmp/environment-gnupg --trust-model always \
        --encrypt --recipient 'hish@environment.test' --output /home/hish/backup/keyvault.gpg; \
    cp -a /tmp/environment-gnupg/. /home/hish/.gnupg/; \
    chown -R hish:hish /home/hish/.gnupg /home/hish/backup; \
    chmod 0755 /home/hish/.gnupg; \
    find /home/hish/.gnupg -type d -exec chmod 0755 {} \;; \
    find /home/hish/.gnupg -type f -exec chmod 0644 {} \;; \
    chmod 0644 /home/hish/backup/keyvault.gpg; \
    rm -rf /tmp/environment-gnupg; \
    touch /var/www/app/database/database.sqlite; \
    chown -R www-data:www-data /var/www/app/storage /var/www/app/bootstrap/cache /var/www/app/database; \
    chmod -R 775 /var/www/app/storage /var/www/app/bootstrap/cache; \
    ln -sfn /etc/apache2/sites-available/000-default.conf /etc/apache2/sites-enabled/000-default.conf; \
    rm -f /etc/nginx/sites-enabled/default.bak; \
    php artisan storage:link || true

EXPOSE 22 80
HEALTHCHECK --interval=30s --timeout=8s --start-period=45s --retries=3 CMD ["/usr/local/bin/environment-healthcheck"]
ENTRYPOINT ["/usr/local/bin/environment-entrypoint"]
