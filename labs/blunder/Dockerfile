# Minimal upstream Bludit 3.9.2 image, pinned to the upstream release commit.
FROM php:7.4-apache-bullseye
ARG BLUDIT_COMMIT=b1fc6cd0be012c038af7ad83ed2209bf7e976f88
RUN printf '%s\n' 'deb [check-valid-until=no] http://archive.debian.org/debian bullseye main' > /etc/apt/sources.list \
    && rm -rf /etc/apt/sources.list.d/* /var/lib/apt/lists/* \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
      curl ca-certificates libonig-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
      libonig5 libpng16-16 libjpeg62-turbo libfreetype6 \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install -j"$(nproc)" mbstring gd \
    && apt-mark manual libonig5 libpng16-16 libjpeg62-turbo libfreetype6 \
    && apt-get purge -y --auto-remove libonig-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /var/www/html \
    && curl -fsSL "https://github.com/bludit/bludit/archive/${BLUDIT_COMMIT}.tar.gz" \
       | tar xz --strip-components=1 -C /var/www/html \
    && a2enmod rewrite \
    && printf '%s\n' '<Directory /var/www/html>' 'AllowOverride All' 'Require all granted' '</Directory>' \
       > /etc/apache2/conf-available/bludit.conf \
    && a2enconf bludit \
    && mkdir -p /var/www/html/bl-content \
    && chown -R www-data:www-data /var/www/html/bl-content \
    && rm -rf /var/www/html/.git /tmp/*
COPY entrypoint.sh /usr/local/bin/blunder-entrypoint
COPY seed-content.php /usr/local/share/blunder/seed-content.php
RUN chmod 0755 /usr/local/bin/blunder-entrypoint
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=90s --retries=9 \
  CMD test -f /var/www/html/bl-content/databases/site.php \
      && curl -fsS --max-time 3 http://127.0.0.1/ >/dev/null || exit 1
ENTRYPOINT ["/usr/local/bin/blunder-entrypoint"]
CMD ["apache2-foreground"]
