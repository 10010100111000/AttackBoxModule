# syntax=docker/dockerfile:1.7

FROM node:12.22.5-bullseye AS strapi-build
ENV CI=true npm_config_audit=false npm_config_fund=false
WORKDIR /build/strapi
COPY strapi/package.json ./package.json
RUN npm install --production --no-audit --no-fund
COPY strapi/ ./
RUN node -e "const p=require('path');if(require('strapi/package.json').version!=='3.0.0-beta.17.4')process.exit(1);if(require('knex/package.json').version!=='0.19.5')process.exit(2);if(require('mysql/package.json').version!=='2.18.1')process.exit(3);const purest=p.dirname(require.resolve('purest/package.json'));const request=p.dirname(require.resolve('request/package.json',{paths:[purest]}));const tough=require.resolve('tough-cookie/package.json',{paths:[request]});if(require(tough).version!=='2.5.0')process.exit(4);require(request)" && npm cache clean --force

FROM node:14.21.3-bullseye AS strapi-admin-build
WORKDIR /build/strapi
COPY --from=strapi-build /build/strapi /build/strapi
RUN NODE_ENV=development npm run build && test -s build/index.html

FROM node:12.22.5-bullseye AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json ./package.json
RUN npm install --production --no-audit --no-fund \
 && node -e "if(require('vue/package.json').version!=='2.6.14')process.exit(1)"

FROM composer:2.8 AS laravel-build
WORKDIR /build/laravel
RUN composer create-project --no-interaction --no-install --no-scripts --prefer-dist laravel/laravel:8.5.19 .
COPY laravel/ /build/laravel/
RUN composer config platform.php 7.4.22 \
 && composer remove --dev facade/ignition --no-update --no-scripts --no-interaction \
 && composer require --no-update --no-scripts --no-interaction laravel/framework:8.43.0 facade/ignition:2.5.1 monolog/monolog:2.7.0 \
 && composer update --no-dev --no-scripts --no-interaction --prefer-dist --optimize-autoloader
RUN printf '%s\n' \
    'APP_NAME=Horizontall' \
    'APP_ENV=local' \
    'APP_KEY=base64:MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY=' \
    'APP_DEBUG=true' \
    'APP_URL=http://127.0.0.1:8000' \
    'LOG_CHANNEL=stack' \
    'DB_CONNECTION=mysql' \
    'DB_HOST=127.0.0.1' \
    'DB_PORT=3306' \
    'DB_DATABASE=strapi' \
    'DB_USERNAME=developer' \
    'DB_PASSWORD="#J!:F9Zt2u"' \
    'CACHE_DRIVER=file' \
    'SESSION_DRIVER=file' \
    'QUEUE_CONNECTION=sync' > .env \
 && grep -A2 '"name": "facade/ignition"' composer.lock | grep -F '"version": "2.5.1"' \
 && grep -A2 '"name": "monolog/monolog"' composer.lock | grep -F '"version": "2.7.0"'

FROM php:7.4.22-cli-bullseye AS runtime
ENV DEBIAN_FRONTEND=noninteractive NODE_ENV=development
ARG DEBIAN_SECURITY_SNAPSHOT=20260903T220410Z
RUN set -eux; \
    for source in /etc/apt/sources.list /etc/apt/sources.list.d/*.list /etc/apt/sources.list.d/*.sources; do \
      [ -f "$source" ] || continue; \
      sed -i "s|http://security.debian.org/debian-security|https://snapshot.debian.org/archive/debian-security/$DEBIAN_SECURITY_SNAPSHOT|g; s|https://security.debian.org/debian-security|https://snapshot.debian.org/archive/debian-security/$DEBIAN_SECURITY_SNAPSHOT|g" "$source"; \
    done; \
    printf 'Acquire::Check-Valid-Until "false";\n' > /etc/apt/apt.conf.d/99snapshot; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl libgl1 nginx mariadb-server openssh-server supervisor tini procps iproute2 netcat-openbsd $PHPIZE_DEPS; \
    docker-php-ext-install -j"$(nproc)" pdo_mysql; \
    apt-get purge -y --auto-remove $PHPIZE_DEPS; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    groupadd --gid 1001 strapi; \
    useradd --uid 1001 --gid 1001 --create-home --home-dir /opt/strapi --shell /bin/bash strapi; \
    groupadd --gid 1000 developer; \
    useradd --uid 1000 --gid 1000 --create-home --home-dir /home/developer --shell /bin/bash developer; \
    passwd -l developer; \
    usermod -p 'x' strapi; \
    mkdir -p /opt/strapi/.ssh /run/sshd /run/mysqld /var/log/supervisor /var/www/horizontall; \
    chmod 0700 /opt/strapi/.ssh; \
    chown strapi:strapi /opt/strapi/.ssh; \
    chown mysql:mysql /run/mysqld; \
    ln -sf /usr/local/bin/node /usr/local/bin/nodejs

COPY --from=strapi-build /usr/local/bin/node /usr/local/bin/node
COPY --from=strapi-build /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
COPY --from=strapi-build /build/strapi /opt/strapi/myapi
COPY --from=strapi-admin-build /build/strapi/build /opt/strapi/myapi/build
COPY --from=frontend-build /build/frontend/node_modules/vue/dist/vue.min.js /var/www/horizontall/assets/vue.min.js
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
RUN set -eux; \
    chown -R strapi:strapi /opt/strapi; \
    chown -R developer:developer /home/developer/myproject; \
    chmod 0755 /home/developer /opt/strapi; \
    chmod 0700 /home/developer/myproject; \
    chown developer:developer /home/developer/user.txt; \
    chmod 0444 /home/developer/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0400 /root/root.txt; \
    chmod 0755 /usr/local/sbin/horizontall-entrypoint /usr/local/sbin/horizontall-start-strapi /usr/local/sbin/horizontall-bootstrap-admin /usr/local/sbin/horizontall-healthcheck; \
    ln -sf /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm; \
    ln -sf /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx; \
    node --version | grep -Fx 'v12.22.5'; \
    npm --version; \
    php --version | grep -F '7.4.22'; \
    php -m | grep -Fx 'pdo_mysql'; \
    php artisan package:discover --ansi; \
    php artisan --version | grep -F 'Laravel Framework 8.43.0'; \
    grep -A2 '"name": "facade/ignition"' composer.lock | grep -F '"version": "2.5.1"'; \
    grep -A2 '"name": "monolog/monolog"' composer.lock | grep -F '"version": "2.7.0"'; \
    nginx -t; \
    ssh-keygen -A; \
    /usr/sbin/sshd -t; \
    rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub

EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=5s --start-period=150s --retries=6 CMD ["/usr/local/sbin/horizontall-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/sbin/horizontall-entrypoint"]
