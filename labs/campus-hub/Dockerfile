FROM php:8.3-cli-alpine

RUN apk add --no-cache sqlite-libs \
    && apk add --no-cache --virtual .build-deps $PHPIZE_DEPS sqlite-dev \
    && docker-php-ext-install pdo_sqlite \
    && apk del .build-deps

WORKDIR /var/www/campushub
COPY . /var/www/campushub
COPY docker/entrypoint.sh /usr/local/bin/campus-entrypoint

RUN chmod 0755 /usr/local/bin/campus-entrypoint \
    && mkdir -p /var/lib/campus-hub \
    && chown -R www-data:www-data /var/lib/campus-hub \
    && find /var/www/campushub -type d -exec chmod 0755 {} \; \
    && find /var/www/campushub -type f -exec chmod 0644 {} \;

USER www-data
EXPOSE 8000

HEALTHCHECK --interval=20s --timeout=4s --start-period=10s --retries=5 \
    CMD php -r "exit(@file_get_contents('http://127.0.0.1:8000/index.php?page=login') === false ? 1 : 0);"

ENTRYPOINT ["/usr/local/bin/campus-entrypoint"]
CMD ["php", "-S", "0.0.0.0:8000", "-t", "public"]
