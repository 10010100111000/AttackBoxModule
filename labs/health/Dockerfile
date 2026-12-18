FROM php:8.3-cli-bookworm AS app-build

RUN apt-get update \
 && apt-get install -y --no-install-recommends curl git unzip libicu-dev libzip-dev libonig-dev libxml2-dev libcurl4-openssl-dev \
 && docker-php-ext-install -j"$(nproc)" bcmath curl intl mbstring pdo_mysql xml zip \
 && rm -rf /var/lib/apt/lists/*

COPY --from=composer:2.8 /usr/bin/composer /usr/local/bin/composer
WORKDIR /var/www/health
RUN curl -fsSL https://codeload.github.com/laravel/laravel/tar.gz/f32d7019cbd0ab0c378b3154c551d0c60c553ebc \
    | tar -xz --strip-components=1
COPY composer.json composer.lock /var/www/health/
RUN composer validate --no-check-publish \
 && composer install --no-dev --no-interaction --prefer-dist --no-progress --optimize-autoloader

COPY app/ /var/www/health/app/
COPY routes/web.php /var/www/health/routes/web.php
COPY routes/console.php /var/www/health/routes/console.php
COPY database/migrations/ /var/www/health/database/migrations/
COPY resources/views/ /var/www/health/resources/views/
COPY resources/css/ /var/www/health/resources/css/
COPY .env.example /var/www/health/.env.example

RUN mkdir -p public/css && cp resources/css/app.css public/css/app.css \
 && composer dump-autoload --no-dev --optimize \
 && php -l app/Http/Controllers/TaskController.php \
 && php -l app/Http/Controllers/HealthChecker.php \
 && php -l app/Rules/SafeUrlRule.php \
 && php -l routes/console.php

RUN curl -fsSL --retry 3 https://github.com/gogs/gogs/releases/download/v0.5.5/linux_amd64.zip -o /tmp/gogs.zip \
 && test "$(stat -c %s /tmp/gogs.zip)" = "7831817" \
 && unzip -q /tmp/gogs.zip -d /opt \
 && chmod +x /opt/gogs/gogs \
 && test "$(od -An -t x1 -j 18 -N 2 /opt/gogs/gogs | tr -d " \\n")" = "3e00" \
 && /opt/gogs/gogs --version \
 && rm -f /tmp/gogs.zip

FROM debian:bookworm-slim AS runtime
ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /var/www/health

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl gnupg \
 && curl -fsSL https://packages.sury.org/php/apt.gpg | gpg --dearmor -o /etc/apt/trusted.gpg.d/php.gpg \
 && echo "deb https://packages.sury.org/php/ bookworm main" > /etc/apt/sources.list.d/php.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php8.3 php8.3-cli php8.3-bcmath php8.3-curl php8.3-intl \
      php8.3-mbstring php8.3-mysql php8.3-opcache php8.3-xml php8.3-zip \
      cron git sqlite3 mariadb-server openssh-server \
 && a2enmod php8.3 rewrite headers \
 && apt-get purge -y gnupg \
 && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /usr/share/doc/* /usr/share/man/* /usr/share/locale/*

COPY --from=app-build /var/www/health /var/www/health
COPY --from=app-build /opt/gogs /opt/gogs

COPY config/apache-health.conf /etc/apache2/sites-available/000-default.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/gogs-app.ini /opt/gogs/custom/conf/app.ini
COPY flags/ /opt/health/flags/
COPY scripts/entrypoint.sh /usr/local/bin/health-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/health-healthcheck
COPY LICENSE-GOGS.txt /usr/share/doc/health/LICENSE-GOGS.txt

RUN set -eux; \
    groupadd --system gogs; \
    useradd --system --gid gogs --home-dir /opt/gogs --shell /usr/sbin/nologin gogs; \
    useradd --create-home --home-dir /home/susanne --shell /bin/bash susanne; \
    mkdir -p /opt/gogs/custom/conf /opt/gogs/data/repositories /opt/gogs/data/attachments /opt/gogs/data/sessions /opt/gogs/log /run/sshd /run/mysqld /var/www/health/storage /var/www/health/bootstrap/cache; \
    chown -R gogs:gogs /opt/gogs; \
    chown -R root:root /opt/health/flags; chmod 0700 /opt/health/flags; chmod 0600 /opt/health/flags/*.txt; \
    chown -R www-data:www-data /var/www/health/storage /var/www/health/bootstrap/cache; \
    chmod -R 0775 /var/www/health/storage /var/www/health/bootstrap/cache; \
    chmod 0755 /usr/local/bin/health-entrypoint /usr/local/bin/health-healthcheck; \
    apache2ctl -t; php -v | head -n 1; /opt/gogs/gogs --version; \
    php -m | grep -E '^(bcmath|curl|intl|mbstring|PDO|pdo_mysql|xml|zip)$'

EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=4 CMD ["/usr/local/bin/health-healthcheck"]
ENTRYPOINT ["/usr/local/bin/health-entrypoint"]
