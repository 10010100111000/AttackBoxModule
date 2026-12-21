FROM php:8.2-apache

ENV APACHE_DOCUMENT_ROOT=/var/www/html

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    mariadb-server \
    mariadb-client \
    sudo \
    git \
    && docker-php-ext-install mysqli pdo pdo_mysql \
    && a2enmod rewrite \
    && rm -rf /var/lib/apt/lists/*

COPY config/init.sql /opt/timing/init.sql
COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY app/ /var/www/html/

RUN chmod +x /usr/local/bin/entrypoint.sh \
    && mkdir -p /var/www/html/uploads \
    && chown -R www-data:www-data /var/www/html

EXPOSE 80

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
    CMD curl -fsS http://127.0.0.1/health.php || exit 1

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
