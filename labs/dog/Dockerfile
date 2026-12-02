FROM debian:12-slim AS upstream
ARG BACKDROP_COMMIT=6c95358d78f1eae7edb2956134b45ab43b8afd59
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git \
 && git clone --depth 1 --branch 1.27.1 https://github.com/backdrop/backdrop.git /src \
 && test "$(git -C /src rev-parse HEAD)" = "$BACKDROP_COMMIT" \
 && rm -rf /src/.git

FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
 apache2 libapache2-mod-php php-cli php-mysql php-mbstring php-xml php-gd php-curl \
 mariadb-server mariadb-client curl ca-certificates openssl \
 && rm -rf /var/lib/apt/lists/* /var/www/html/* \
 && a2enmod rewrite \
 && mkdir -p /run/mysqld /var/www/html /opt/dog \
 && chown mysql:mysql /run/mysqld
COPY --from=upstream /src/ /var/www/html/
COPY scripts/entrypoint.sh /usr/local/bin/dog-entrypoint
COPY scripts/seed.php /opt/dog/seed.php
COPY config/site.conf /etc/apache2/sites-available/000-default.conf
RUN chmod 0755 /usr/local/bin/dog-entrypoint \
 && php -l /opt/dog/seed.php \
 && apache2ctl configtest
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=90s --retries=6 CMD curl -fsS http://127.0.0.1/ | grep -q 'Dog Blog'
ENTRYPOINT ["/usr/local/bin/dog-entrypoint"]
