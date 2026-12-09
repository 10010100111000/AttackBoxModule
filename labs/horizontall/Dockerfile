# syntax=docker/dockerfile:1.7
FROM node:12.22.5-bullseye AS strapi-build
ENV CI=true npm_config_audit=false npm_config_fund=false
RUN npm install --global strapi@3.0.0-beta.17.4
RUN strapi new /build/strapi --use-npm --no-run --dbclient mysql --dbhost 127.0.0.1 --dbport 3306 --dbname strapi --dbusername developer --dbpassword '#J!:F9Zt2u'
WORKDIR /build/strapi
RUN strapi generate:api review name:string description:text stars:integer --tpl bookshelf
COPY strapi/ /build/strapi/
RUN node -e "const fs=require('fs');const p=JSON.parse(fs.readFileSync('package.json'));p.dependencies.knex='0.19.5';p.dependencies.mysql='2.18.1';fs.writeFileSync('package.json',JSON.stringify(p,null,2)+'\n')"
RUN npm install --production --no-audit --no-fund && npm cache clean --force && node -e "if(require('strapi/package.json').version!=='3.0.0-beta.17.4')process.exit(1);if(require('knex/package.json').version!=='0.19.5')process.exit(2)"

FROM composer:2.8 AS laravel-build
WORKDIR /build/laravel
RUN composer create-project --no-interaction --no-install --no-scripts --prefer-dist laravel/laravel:8.5.19 .
COPY laravel/ /build/laravel/
RUN composer config platform.php 7.4.22 \
 && composer remove --dev facade/ignition --no-update --no-scripts --no-interaction \
 && composer require --no-update --no-scripts --no-interaction laravel/framework:8.43.0 facade/ignition:2.5.1 \
 && composer update --no-dev --no-interaction --prefer-dist --optimize-autoloader
RUN printf '%s\n' 'APP_NAME=Horizontall' 'APP_ENV=local' 'APP_KEY=' 'APP_DEBUG=true' 'APP_URL=http://127.0.0.1:8000' 'LOG_CHANNEL=stack' 'DB_CONNECTION=mysql' 'DB_HOST=127.0.0.1' 'DB_PORT=3306' 'DB_DATABASE=strapi' 'DB_USERNAME=developer' 'DB_PASSWORD="#J!:F9Zt2u"' 'CACHE_DRIVER=file' 'SESSION_DRIVER=file' 'QUEUE_CONNECTION=sync' > .env \
 && php artisan key:generate --force \
 && php artisan --version | grep -F 'Laravel Framework 8.43.0' \
 && grep -F '"version": "2.5.1"' vendor/facade/ignition/composer.json

FROM php:7.4.22-cli-bullseye AS runtime
ENV DEBIAN_FRONTEND=noninteractive NODE_ENV=development
RUN set -eux; \
    installed=0; \
    for attempt in 1 2 3 4; do \
      rm -rf /var/lib/apt/lists/*; \
      if ! apt-get update; then sleep 5; continue; fi; \
      if apt-get install -y --no-install-recommends ca-certificates curl nginx mariadb-server openssh-server supervisor tini procps iproute2 netcat-openbsd $PHPIZE_DEPS; then installed=1; break; fi; \
      if [ "$attempt" -eq 4 ]; then exit 1; fi; \
      sleep 5; \
    done; \
    test "$installed" -eq 1; \
    docker-php-ext-install -j"$(nproc)" pdo_mysql; \
    apt-get purge -y --auto-remove $PHPIZE_DEPS; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    groupadd --system strapi; \
    useradd --system --create-home --home-dir /home/strapi --shell /bin/bash --gid strapi strapi; \
    useradd --create-home --home-dir /home/developer --shell /bin/bash developer; \
    passwd -l developer; \
    mkdir -p /run/sshd /run/mysqld /var/log/supervisor /opt/strapi /var/www/horizontall /home/strapi/.ssh; \
    chmod 0700 /home/strapi/.ssh; \
    chown strapi:strapi /home/strapi/.ssh; \
    chown mysql:mysql /run/mysqld; \
    ln -sf /usr/local/bin/node /usr/local/bin/nodejs

COPY --from=strapi-build /usr/local/bin/node /usr/local/bin/node
COPY --from=strapi-build /usr/local/bin/npm /usr/local/bin/npm
COPY --from=strapi-build /usr/local/bin/npx /usr/local/bin/npx
COPY --from=strapi-build /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
COPY --from=strapi-build /build/strapi /opt/strapi
COPY --from=laravel-build /build/laravel /home/developer/myproject
COPY public/ /var/www/horizontall/
COPY flags/user.txt /home/developer/user.txt
COPY flags/root.txt /root/root.txt
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/supervisord.conf /etc/supervisor/conf.d/horizontall.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/sbin/horizontall-entrypoint
COPY scripts/start-strapi.sh /usr/local/sbin/horizontall-start-strapi
COPY scripts/bootstrap-admin.sh /usr/local/sbin/horizontall-bootstrap-admin
COPY scripts/healthcheck.sh /usr/local/sbin/horizontall-healthcheck

WORKDIR /home/developer/myproject
RUN set -eux; chown -R strapi:strapi /opt/strapi; chown -R developer:developer /home/developer/myproject; chmod 0755 /home/developer; chmod 0700 /home/developer/myproject; chown developer:developer /home/developer/user.txt; chmod 0444 /home/developer/user.txt; chown root:root /root/root.txt; chmod 0400 /root/root.txt; chmod 0755 /usr/local/sbin/horizontall-entrypoint /usr/local/sbin/horizontall-start-strapi /usr/local/sbin/horizontall-bootstrap-admin /usr/local/sbin/horizontall-healthcheck; node --version | grep -Fx 'v12.22.5'; npm --version; php --version | grep -F '7.4.22'; php -m | grep -Fx 'pdo_mysql'; php artisan --version | grep -F 'Laravel Framework 8.43.0'; grep -F '"version": "2.5.1"' vendor/facade/ignition/composer.json; nginx -t; ssh-keygen -A; /usr/sbin/sshd -t; rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub

EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=150s --retries=6 CMD ["/usr/local/sbin/horizontall-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/sbin/horizontall-entrypoint"]
