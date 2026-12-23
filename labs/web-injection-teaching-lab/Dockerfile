# syntax=docker/dockerfile:1.7
# PHP 7.4 is intentional for this isolated teaching environment.
FROM php:7.4.33-apache-bullseye@sha256:18b3497ee7f2099a90b66c23a0bc3d5261b12bab367263e1b40e9b004c39e882

ENV DEBIAN_FRONTEND=noninteractive \
    LAB_DATA_DIR=/var/lib/web-injection-lab \
    LAB_UPLOAD_DIR=/var/lib/web-injection-lab/uploads

# Bullseye is archived. Keep the PHP image's PHP build and use the signed
# Debian archive only for the ImageMagick runtime dependency.
RUN set -eux; \
    printf '%s\n' 'deb http://archive.debian.org/debian bullseye main' > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99-archive; \
    apt-get update; \
    apt-get install -y --no-install-recommends imagemagick curl; \
    rm -rf /var/lib/apt/lists/*; \
    a2enmod rewrite headers; \
    test -x /usr/bin/convert; \
    php -r 'if (PHP_VERSION_ID !== 70433) { fwrite(STDERR, PHP_VERSION . PHP_EOL); exit(1); }'

COPY config/000-default.conf /etc/apache2/sites-available/web-injection-lab.conf
COPY config/php.ini /usr/local/etc/php/conf.d/99-web-injection-lab.ini
COPY app/ /var/www/html/app/
COPY public/ /var/www/html/public/
COPY seed/ /opt/web-injection-lab/seed/
COPY scripts/entrypoint.sh /usr/local/bin/web-injection-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/web-injection-healthcheck
COPY scripts/reset-lab.sh /usr/local/bin/web-injection-reset
COPY scripts/reset-lab.sh /usr/local/bin/web-injection-reset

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
      /usr/local/bin/web-injection-reset; \
    find /var/www/html/app /var/www/html/public -type f -name '*.php' -print0 \
      | xargs -0 -n1 php -l; \
    apache2ctl -t

EXPOSE 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=25s --retries=4 \
  CMD ["/usr/local/bin/web-injection-healthcheck"]
ENTRYPOINT ["/usr/local/bin/web-injection-entrypoint"]
