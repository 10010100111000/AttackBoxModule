# syntax=docker/dockerfile:1.7
# Build the genuine Strapi 3 application on its matching Node runtime.
FROM node:12.22.5-buster AS strapi-build
ENV CI=true NODE_ENV=production
WORKDIR /build
RUN npm install --global strapi@3.0.0-beta.17.4
RUN strapi new /build/strapi --use-npm --no-run --dbclient=mysql --dbhost=127.0.0.1 --dbport=3306 --dbname=strapi --dbusername=strapi --dbpassword=strapi-lab-password
WORKDIR /build/strapi
COPY strapi/ /build/strapi/
RUN npm install --production --no-audit --no-fund && npm cache clean --force && node -e "if(require('strapi/package.json').version!=='3.0.0-beta.17.4')process.exit(1)"

FROM composer:2.8 AS laravel-build
WORKDIR /build/laravel
RUN composer create-project --no-interaction --prefer-dist laravel/laravel:8.43.0 .
COPY laravel/ /build/laravel/
RUN composer require --no-interaction --no-dev --with-all-dependencies facade/ignition:2.5.1 && composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader

# Runtime integration is intentionally kept separate from the application build
# so all services can be tested in one isolated network namespace.
FROM debian:bullseye-slim AS runtime
ENV DEBIAN_FRONTEND=noninteractive NODE_ENV=production
RUN set -eux; apt-get update; apt-get install -y --no-install-recommends ca-certificates curl nginx openssh-server mariadb-server php7.4-fpm php7.4-cli php7.4-mysql php7.4-xml php7.4-mbstring php7.4-curl php7.4-zip php7.4-bcmath php7.4-gd supervisor tini procps; rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; groupadd --system strapi; useradd --system --create-home --home-dir /home/strapi --shell /bin/bash --gid strapi strapi; useradd --create-home --home-dir /home/developer --shell /bin/bash developer; mkdir -p /run/sshd /run/mysqld /run/php /run/nginx /var/log/supervisor /opt/strapi /var/www/laravel /var/www/horizontall; chown mysql:mysql /run/mysqld; rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub
COPY --from=strapi-build /build/strapi /opt/strapi
COPY --from=laravel-build /build/laravel /var/www/laravel
COPY public/ /var/www/horizontall/
COPY flags/user.txt /home/developer/user.txt
COPY flags/root.txt /root/root.txt
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/supervisord.conf /etc/supervisor/conf.d/horizontall.conf
COPY config/sshd_config /etc/ssh/sshd_config.d/60-horizontall.conf
COPY config/php-fpm-pool.conf /etc/php/7.4/fpm/pool.d/www.conf
COPY scripts/entrypoint.sh /usr/local/sbin/horizontall-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/horizontall-healthcheck
RUN set -eux; chown -R strapi:strapi /opt/strapi; chown -R www-data:www-data /var/www/laravel/storage /var/www/laravel/bootstrap/cache; chown developer:developer /home/developer/user.txt; chmod 0444 /home/developer/user.txt; chown root:root /root/root.txt; chmod 0400 /root/root.txt; chmod 0755 /usr/local/sbin/horizontall-entrypoint /usr/local/sbin/horizontall-healthcheck; install -d -o mysql -g mysql -m 0755 /var/lib/mysql; nginx -t; php-fpm7.4 -t; /usr/sbin/sshd -t
EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=90s --retries=5 CMD ["/usr/local/sbin/horizontall-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/sbin/horizontall-entrypoint"]
