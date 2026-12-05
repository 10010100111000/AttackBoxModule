FROM php:8.3-apache

RUN apt-get update \
    && apt-get install -y --no-install-recommends libsqlite3-dev curl \
    && docker-php-ext-install pdo_sqlite \
    && a2enmod headers \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /var/www/campushub
COPY . /var/www/campushub
COPY docker/apache-campus.conf /etc/apache2/sites-available/000-default.conf
COPY docker/entrypoint.sh /usr/local/bin/campus-entrypoint

RUN chmod 0755 /usr/local/bin/campus-entrypoint \
    && mkdir -p /var/lib/campus-hub \
    && chown -R www-data:www-data /var/lib/campus-hub \
    && find /var/www/campushub -type d -exec chmod 0755 {} \; \
    && find /var/www/campushub -type f -exec chmod 0644 {} \;

ENV CAMPUS_WEBHOOK_SECRET=campus-local-gateway-secret
EXPOSE 80

HEALTHCHECK --interval=20s --timeout=4s --start-period=10s --retries=5 \
    CMD php -r "exit(@file_get_contents('http://127.0.0.1/index.php') === false ? 1 : 0);"

ENTRYPOINT ["/usr/local/bin/campus-entrypoint"]
CMD ["apache2-foreground"]
