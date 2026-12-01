# Resolve and lock the real Laravel/UniSharp application in a PHP 8.2.28 build stage.
FROM php:8.2.28-cli-bookworm AS app-build
RUN apt-get update \
 && apt-get install -y --no-install-recommends git unzip gnupg openssl libsqlite3-dev libzip-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev libonig-dev \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" exif gd mbstring zip \
 && rm -rf /var/lib/apt/lists/*
COPY --from=composer:2.8 /usr/bin/composer /usr/bin/composer
WORKDIR /var/www/app
RUN composer create-project --no-install --no-scripts --prefer-dist laravel/laravel /tmp/laravel 11.3.0 \
 && cp -a /tmp/laravel/. /var/www/app/ \
 && rm -rf /tmp/laravel
COPY app/ /var/www/app/
COPY build/initialize_database.php /tmp/initialize_database.php
COPY build/create_hish_identity.sh /tmp/create_hish_identity.sh
COPY build/verify_lfm_filename.php /tmp/verify_lfm_filename.php
RUN mkdir -p bootstrap/cache storage/framework/cache storage/framework/sessions storage/framework/views storage/logs database \
 && cp .env.example .env \
 && composer install --no-dev --no-scripts --no-interaction --prefer-dist --no-progress --optimize-autoloader \
 && app_key="$(php -r 'echo base64_encode(random_bytes(32));')" \
 && sed -i "s|^APP_KEY=.*|APP_KEY=base64:\${app_key}|" .env \
 && chmod 0755 /tmp/create_hish_identity.sh \
 && /tmp/create_hish_identity.sh \
 && php /tmp/verify_lfm_filename.php \
 && mkdir -p storage/app/public \
 && ln -s ../storage/app/public public/storage \
 && rm -rf /tmp/initialize_database.php /tmp/create_hish_identity.sh /tmp/verify_lfm_filename.php tests .git

# Debian 12 runtime: Nginx edge -> Apache -> PHP-FPM; OpenSSH for the Linux stage.
FROM php:8.2.28-fpm-bookworm AS runtime
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 nginx supervisor openssh-server sudo gnupg sqlite3 procps curl ca-certificates \
      libsqlite3-dev libzip-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev libonig-dev \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" exif gd mbstring zip \
 && a2enmod rewrite proxy proxy_fcgi headers setenvif mime \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /usr/share/doc/* /usr/share/man/*

WORKDIR /var/www/app
COPY --from=app-build /var/www/app /var/www/app
COPY --from=app-build /out/hish-password.hash /tmp/hish-password.hash
COPY --from=app-build /out/keyvault.gpg /tmp/keyvault.gpg
COPY --from=app-build /out/gnupg/ /tmp/environment-gnupg/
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
    password_hash="$(cat /tmp/hish-password.hash)"; \
    test -n "$password_hash"; \
    useradd --create-home --home-dir /home/hish --shell /bin/bash --password "$password_hash" hish; \
    unset password_hash; \
    mkdir -p /home/hish/.gnupg /home/hish/backup; \
    cp -a /tmp/environment-gnupg/. /home/hish/.gnupg/; \
    cp /tmp/keyvault.gpg /home/hish/backup/keyvault.gpg; \
    chown -R hish:hish /home/hish/.gnupg /home/hish/backup; \
    chmod 0755 /home/hish /home/hish/.gnupg; \
    find /home/hish/.gnupg -type d -exec chmod 0755 {} \;; \
    find /home/hish/.gnupg -type f -exec chmod 0644 {} \;; \
    chmod 0644 /home/hish/backup/keyvault.gpg; \
    rm -rf /tmp/environment-gnupg /tmp/keyvault.gpg /tmp/hish-password.hash; \
    chmod 0750 /var/lib/environment; \
    chown root:www-data /var/lib/environment; \
    chmod 0640 /var/lib/environment/web.txt; \
    chown root:www-data /var/lib/environment/web.txt; \
    chmod 0600 /root/root.txt; \
    chown root:root /root/root.txt; \
    chmod 0755 /usr/local/bin/environment-entrypoint /usr/local/bin/environment-healthcheck /usr/bin/systeminfo; \
    chmod 0644 /etc/ssh/sshd_config.d/60-environment.conf; \
    printf '%s\n' 'Defaults env_keep += "ENV BASH_ENV"' 'hish ALL=(ALL) /usr/bin/systeminfo' > /etc/sudoers.d/hish-systeminfo; \
    chmod 0440 /etc/sudoers.d/hish-systeminfo; \
    visudo -cf /etc/sudoers; \
    chown -R www-data:www-data /var/www/app/storage /var/www/app/bootstrap/cache /var/www/app/database; \
    chmod -R 775 /var/www/app/storage /var/www/app/bootstrap/cache; \
    ln -sfn /etc/apache2/sites-available/000-default.conf /etc/apache2/sites-enabled/000-default.conf

COPY --chown=hish:hish flags/user.txt /home/hish/user.txt
RUN chmod 0600 /home/hish/user.txt \
 && chown hish:hish /home/hish/user.txt

EXPOSE 22 80
HEALTHCHECK --interval=30s --timeout=8s --start-period=45s --retries=3 CMD ["/usr/local/bin/environment-healthcheck"]
ENTRYPOINT ["/usr/local/bin/environment-entrypoint"]
