# syntax=docker/dockerfile:1.7
# PHP 7.4 is intentional for this isolated teaching environment.
FROM php:7.4.33-apache-bullseye@sha256:18b3497ee7f2099a90b66c23a0bc3d5261b12bab367263e1b40e9b004c39e882

COPY --from=composer:2.2.34@sha256:87195c17567ac3307a7fb1661335176f2da60279e2e7d113e4d6855147b323cf /usr/bin/composer /usr/local/bin/composer

ENV DEBIAN_FRONTEND=noninteractive \
    LAB_DATA_DIR=/var/lib/web-injection-lab \
    LAB_UPLOAD_DIR=/var/lib/web-injection-lab/uploads \
    LAB_DB_HOST=127.0.0.1 \
    LAB_DB_PORT=3306 \
    LAB_DB_NAME=northstar \
    LAB_DB_USER=northstar_app \
    LAB_DB_PASSWORD=northstar-lab-74

# Bullseye is archived. Keep the PHP image's PHP build and use the signed
# Debian archive only for the ImageMagick runtime dependency.
RUN set -eux; \
    printf '%s\n' 'deb http://archive.debian.org/debian bullseye main' > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99-archive; \
    apt-get update; \
    apt-get install -y --no-install-recommends imagemagick curl unzip apt-transport-https; \
    printf '%s\\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d; \
    chmod 0755 /usr/sbin/policy-rc.d; \
    curl -fsSL https://r.mariadb.com/downloads/mariadb_repo_setup -o /tmp/mariadb_repo_setup; \
    echo '8481e29c97100ed53465c0444e35eba044085dd7cea9c20f2484d12e73528d16  /tmp/mariadb_repo_setup' | sha256sum -c -; \
    bash /tmp/mariadb_repo_setup --mariadb-server-version='mariadb-10.11.18' --skip-os-eol-check; \
    apt-get update; \
    MARIADB_VERSION='1:10.11.18+maria~deb11'; \
    apt-get install -y --no-install-recommends \
      mariadb-server="$MARIADB_VERSION" \
      mariadb-client="$MARIADB_VERSION" \
      mariadb-server-core="$MARIADB_VERSION" \
      mariadb-client-core="$MARIADB_VERSION"; \
    rm -f /usr/sbin/policy-rc.d /tmp/mariadb_repo_setup; \
    rm -rf /var/lib/apt/lists/*; \
    a2enmod rewrite headers cgi status proxy proxy_http; \
    apache2 -v; \
    dpkg-query -W -f='${binary:Package}=${Version}\n' apache2-bin apache2-data apache2-utils; \
    APACHE_BIN_VERSION="$(dpkg-query -W -f='${Version}' apache2-bin)"; \
    test "$APACHE_BIN_VERSION" = '2.4.54-1~deb11u1'; \
    MARIADB_PACKAGE_VERSION="$(dpkg-query -W -f='${Version}' mariadb-server)"; \
    test "$MARIADB_PACKAGE_VERSION" = '1:10.11.18+maria~deb11'; \
    php -m | grep -qi '^pdo_mysql    test -x /usr/bin/convert; \
    php -r 'if (PHP_VERSION_ID !== 70433) { fwrite(STDERR, PHP_VERSION . PHP_EOL); exit(1); }'

COPY config/000-default.conf /etc/apache2/sites-available/web-injection-lab.conf
COPY config/php.ini /usr/local/etc/php/conf.d/99-web-injection-lab.ini
COPY config/99-web-injection-lab.cnf /etc/mysql/mariadb.conf.d/99-web-injection-lab.cnf
COPY database/ /opt/web-injection-lab/database/
COPY composer.json /var/www/html/composer.json
RUN set -eux; \
    cd /var/www/html; \
    COMPOSER_ALLOW_SUPERUSER=1 composer update --no-dev --prefer-dist --no-interaction --no-progress --no-scripts; \
    rm -f /usr/local/bin/composer; \
    rm -rf /root/.composer/cache
COPY app/ /var/www/html/app/
COPY public/ /var/www/html/public/
COPY cgi-bin/ /usr/lib/cgi-bin/
COPY internal-backend/ /var/www/html/internal-backend/
COPY seed/ /opt/web-injection-lab/seed/
COPY scripts/entrypoint.sh /usr/local/bin/web-injection-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/web-injection-healthcheck
COPY scripts/reset-lab.sh /usr/local/bin/web-injection-reset
COPY scripts/seed-products.php /usr/local/bin/web-injection-seed-products

RUN set -eux; \
    a2dissite 000-default; \
    a2ensite web-injection-lab; \
    mkdir -p /var/lib/web-injection-lab/documents \
      /var/lib/web-injection-lab/uploads/source \
      /var/www/html/public/uploads/thumbs; \
    chown -R www-data:www-data /var/lib/web-injection-lab \
      /var/www/html/public/uploads; \
    chmod 0755 /usr/local/bin/web-injection-entrypoint \
      /usr/local/bin/web-injection-healthcheck \
      /usr/local/bin/web-injection-reset \
      /usr/local/bin/web-injection-seed-products; \
    chmod 0755 /usr/lib/cgi-bin/supplier-label-preview.cgi \
      /usr/lib/cgi-bin/supplier-label-preview-safe.cgi; \
    apache2ctl -M 2>/dev/null | grep -q 'cgi_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'proxy_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'proxy_http_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'alias_module'; \
    php -l /usr/local/bin/web-injection-seed-products; \
    find /var/www/html/internal-backend -type f -name '*.php' -print0 | xargs -0 -n1 php -l; \
    find /var/www/html/app /var/www/html/public -type f -name '*.php' -print0 \
      | xargs -0 -n1 php -l; \
    apache2ctl -t

EXPOSE 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=25s --retries=4 \
  CMD ["/usr/local/bin/web-injection-healthcheck"]
ENTRYPOINT ["/usr/local/bin/web-injection-entrypoint"]
; \
    test -x /usr/bin/convert; \
    php -r 'if (PHP_VERSION_ID !== 70433) { fwrite(STDERR, PHP_VERSION . PHP_EOL); exit(1); }'

COPY config/000-default.conf /etc/apache2/sites-available/web-injection-lab.conf
COPY config/php.ini /usr/local/etc/php/conf.d/99-web-injection-lab.ini
COPY config/99-web-injection-lab.cnf /etc/mysql/mariadb.conf.d/99-web-injection-lab.cnf
COPY database/ /opt/web-injection-lab/database/
COPY composer.json /var/www/html/composer.json
RUN set -eux; \
    cd /var/www/html; \
    COMPOSER_ALLOW_SUPERUSER=1 composer update --no-dev --prefer-dist --no-interaction --no-progress --no-scripts; \
    rm -f /usr/local/bin/composer; \
    rm -rf /root/.composer/cache
COPY app/ /var/www/html/app/
COPY public/ /var/www/html/public/
COPY cgi-bin/ /usr/lib/cgi-bin/
COPY internal-backend/ /var/www/html/internal-backend/
COPY seed/ /opt/web-injection-lab/seed/
COPY scripts/entrypoint.sh /usr/local/bin/web-injection-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/web-injection-healthcheck
COPY scripts/reset-lab.sh /usr/local/bin/web-injection-reset
COPY scripts/seed-products.php /usr/local/bin/web-injection-seed-products

RUN set -eux; \
    a2dissite 000-default; \
    a2ensite web-injection-lab; \
    mkdir -p /var/lib/web-injection-lab/documents \
      /var/lib/web-injection-lab/uploads/source \
      /var/www/html/public/uploads/thumbs; \
    chown -R www-data:www-data /var/lib/web-injection-lab \
      /var/www/html/public/uploads; \
    chmod 0755 /usr/local/bin/web-injection-entrypoint \
      /usr/local/bin/web-injection-healthcheck \
      /usr/local/bin/web-injection-reset \
      /usr/local/bin/web-injection-seed-products; \
    chmod 0755 /usr/lib/cgi-bin/supplier-label-preview.cgi \
      /usr/lib/cgi-bin/supplier-label-preview-safe.cgi; \
    apache2ctl -M 2>/dev/null | grep -q 'cgi_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'proxy_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'proxy_http_module'; \
    apache2ctl -M 2>/dev/null | grep -q 'alias_module'; \
    find /var/www/html/internal-backend -type f -name '*.php' -print0 | xargs -0 -n1 php -l; \
    find /var/www/html/app /var/www/html/public -type f -name '*.php' -print0 \
      | xargs -0 -n1 php -l; \
    apache2ctl -t

EXPOSE 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=25s --retries=4 \
  CMD ["/usr/local/bin/web-injection-healthcheck"]
ENTRYPOINT ["/usr/local/bin/web-injection-entrypoint"]
