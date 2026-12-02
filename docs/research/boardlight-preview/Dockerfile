# Copy the complete application and upstream initialization scripts, not its OS/toolchain layers.
FROM dolibarr/dolibarr:24.0.4 AS upstream
FROM debian:trixie-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-php8.4 php8.4-cli php8.4-mysql php8.4-gd \
    php8.4-curl php8.4-mbstring php8.4-xml php8.4-zip php8.4-intl \
    php8.4-soap php8.4-opcache php8.4-tidy \
    mariadb-server mariadb-client curl ca-certificates tini \
    && rm -rf /var/lib/apt/lists/* /var/lib/mysql/* /var/www/html/* \
    && a2dismod status && a2dismod -f autoindex \
    && a2disconf serve-cgi-bin \
    && mkdir -p /var/www/html /var/www/documents /var/www/scripts \
    && ln -s /var/www/html /var/www/htdocs
COPY --from=upstream --chown=www-data:www-data /var/www/html/ /var/www/html/
COPY --from=upstream --chown=www-data:www-data /var/www/scripts/ /var/www/scripts/
COPY --from=upstream /usr/local/bin/docker-run.sh /usr/local/bin/docker-run.sh
COPY entrypoint.sh /usr/local/bin/boardlight-entrypoint
COPY seed.php /var/www/scripts/before-starting.d/90-boardlight-seed.php
RUN printf '%s\n' '#!/bin/sh' '. /etc/apache2/envvars' 'mkdir -p "$APACHE_RUN_DIR" "$APACHE_LOCK_DIR"' 'exec /usr/sbin/apache2 -DFOREGROUND "$@"' > /usr/local/bin/apache2-foreground \
    && chmod 0755 /usr/local/bin/apache2-foreground /usr/local/bin/boardlight-entrypoint /usr/local/bin/docker-run.sh \
    && install -d -o www-data -g www-data /var/www/documents /var/www/html/custom \
    && printf '%s\n' 'ServerTokens Prod' 'ServerSignature Off' > /etc/apache2/conf-available/boardlight-security.conf \
    && a2enconf boardlight-security
ENV PHP_INI_DIR=/etc/php/8.4/apache2 \
    PHP_INI_DATE_TIMEZONE=UTC PHP_INI_MEMORY_LIMIT=256M \
    PHP_INI_UPLOAD_MAX_FILESIZE=20M PHP_INI_POST_MAX_SIZE=22M PHP_INI_ALLOW_URL_FOPEN=0 \
    DOLI_VERSION=24.0.4 DOLI_INSTALL_AUTO=1 DOLI_DB_TYPE=mysqli DOLI_DB_SSL=false \
    DOLI_DB_HOST=127.0.0.1 DOLI_DB_HOST_PORT=3306 DOLI_DB_NAME=dolibarr DOLI_DB_USER=dolibarr \
    DOLI_AUTH=dolibarr DOLI_CRON=0 DOLI_PROD=1 DOLI_INIT_DEMO=0 \
    WWW_USER_ID=33 WWW_GROUP_ID=33 DOLI_COMPANY_NAME="BoardLight Demo" \
    DOLI_COMPANY_COUNTRYCODE=US DOLI_ENABLE_MODULES=Societe,Product,Commande,Facture,Stock
WORKDIR /var/www/html
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=180s --retries=12 CMD test -f /var/www/documents/.boardlight-fixtures-v1 && mariadb-admin ping --socket=/run/mysqld/mysqld.sock --silent && curl -fsS --max-time 3 http://127.0.0.1/ >/dev/null || exit 1
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/boardlight-entrypoint"]
CMD ["apache2-foreground"]
