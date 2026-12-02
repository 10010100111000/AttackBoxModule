FROM debian:12-slim AS upstream
ARG BACKDROP_COMMIT=6c95358d78f1eae7edb2956134b45ab43b8afd59
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git \
 && git clone --depth 1 --branch 1.27.1 https://github.com/backdrop/backdrop.git /src \
 && test "$(git -C /src rev-parse HEAD)" = "$BACKDROP_COMMIT" \
 && rm -rf /src/.git
ARG BEE_COMMIT=9d8e9fe356a8712021ffbff7b5b345c3afedc4ee
RUN git clone --depth 1 --branch 1.x-1.1.0 https://github.com/backdrop-contrib/bee.git /bee \
 && test "$(git -C /bee rev-parse HEAD)" = "$BEE_COMMIT" \
 && rm -rf /bee/.git

FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
 apache2 libapache2-mod-php php-cli php-mysql php-mbstring php-xml php-gd php-curl \
 mariadb-server mariadb-client curl ca-certificates openssl \
 && rm -rf /var/lib/apt/lists/* /var/www/html/* \
 && a2enmod rewrite \
 && mkdir -p /run/mysqld /var/www/html /opt/dog \
 && chown mysql:mysql /run/mysqld \
 && useradd --create-home --shell /bin/bash johncusack
COPY --from=upstream /src/ /var/www/html/
COPY --from=upstream /bee/ /opt/bee/
RUN chmod 0755 /opt/bee/bee.php && ln -s /opt/bee/bee.php /usr/local/bin/bee && bee version
COPY scripts/entrypoint.sh /usr/local/bin/dog-entrypoint
COPY scripts/seed.php /opt/dog/seed.php
COPY config/site.conf /etc/apache2/sites-available/000-default.conf
COPY flags/user.txt /home/johncusack/user.txt
COPY flags/root.txt /root/root.txt
RUN chmod 0755 /usr/local/bin/dog-entrypoint \
 && chown johncusack:johncusack /home/johncusack/user.txt \
 && chmod 0400 /home/johncusack/user.txt \
 && chmod 0600 /root/root.txt \
 && php -l /opt/dog/seed.php \
 && apache2ctl configtest
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=90s --retries=6 CMD curl -fsS http://127.0.0.1/ | grep -q 'Dog Blog'
ENTRYPOINT ["/usr/local/bin/dog-entrypoint"]
