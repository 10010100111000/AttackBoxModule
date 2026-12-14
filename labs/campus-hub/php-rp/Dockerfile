FROM composer:2.8 AS vendor
WORKDIR /app
COPY composer.json composer.lock ./
RUN composer install --no-dev --prefer-dist --no-interaction --no-progress --optimize-autoloader

FROM php:8.3-cli-alpine
ENV APP_ENV=production
WORKDIR /app
COPY --from=vendor /app/vendor ./vendor
COPY src ./src
COPY public ./public
RUN mkdir -p /var/lib/campus-hub-rp/cache \
    && chown -R www-data:www-data /app /var/lib/campus-hub-rp \
    && chmod 0700 /var/lib/campus-hub-rp /var/lib/campus-hub-rp/cache
USER www-data
EXPOSE 8080
VOLUME ["/var/lib/campus-hub-rp"]
HEALTHCHECK --interval=20s --timeout=3s --start-period=10s --retries=3 \
  CMD php -r "exit(@file_get_contents('http://127.0.0.1:8080/health') === false ? 1 : 0);"
CMD ["php", "-S", "0.0.0.0:8080", "-t", "public", "public/router.php"]
