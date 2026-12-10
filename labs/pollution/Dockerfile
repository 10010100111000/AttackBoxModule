# syntax=docker/dockerfile:1.7
FROM node:16.20.2-bullseye-slim AS node-deps
WORKDIR /opt/pollution_api
COPY node/package.json ./package.json
RUN npm install --omit=dev --no-audit --no-fund \
 && npm cache clean --force

FROM php:8.1.13-fpm-bullseye
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC

RUN set -eux; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20221203T000000Z/ bullseye main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20221203T000000Z/ bullseye-security main' \
      > /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot; \
    printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d; chmod 0755 /usr/sbin/policy-rc.d; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      apache2 apache2-utils mariadb-server redis-server openssh-server \
      libfcgi-bin curl ca-certificates python3 python3-requests \
      procps cron netcat-openbsd iproute2 libatomic1 libstdc++6 libcurl4-openssl-dev libonig-dev libxml2-dev; \
    docker-php-ext-install mysqli pdo_mysql xml curl mbstring; \
    pecl install redis-5.3.7; \
    docker-php-ext-enable redis; \
    rm -rf /var/lib/apt/lists/* /tmp/pear; \
    rm -f /etc/ssh/ssh_host_*; \
    rm -f /etc/apt/apt.conf.d/99snapshot /usr/sbin/policy-rc.d

RUN set -eux; \
    groupadd --gid 1002 victor; \
    useradd --uid 1002 --gid 1002 --create-home --home-dir /home/victor --shell /bin/bash victor; \
    install -d -o root -g root -m 0755 /run/sshd /run/php; \
    install -d -o victor -g victor -m 0700 /home/victor/.ssh; \
    install -d -o root -g victor -m 0750 /home/victor/pollution_api /home/victor/pollution_api/logs /home/victor/pollution_api/logs/register /home/victor/pollution_api/logs/login /home/victor/pollution_api/logs/message; \
    install -d -o root -g root -m 0700 /var/lib/pollution/flags; \
    install -d -o www-data -g www-data -m 0775 /var/www/forum/uploads /var/www/forum/cache /var/www/forum/cache/themes; \
    install -d -o www-data -g www-data -m 0775 /var/www/forum/inc; \
    install -d -o root -g root -m 0755 /var/www/collect/public /var/www/developers /var/www/developers/public; \
    chmod 0700 /home/victor; \
    ln -s /home/victor/pollution_api /root/pollution_api

COPY --from=node-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=node-deps /opt/pollution_api/node_modules /home/victor/pollution_api/node_modules
COPY --from=node-deps /opt/pollution_api/package-lock.json /home/victor/pollution_api/package-lock.json
COPY node/ /home/victor/pollution_api/
COPY config/apache-vhosts.conf /etc/apache2/sites-available/pollution.conf
COPY config/redis.conf /etc/redis/redis.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/www.conf /usr/local/etc/php-fpm.d/www.conf
COPY config/victor.conf /usr/local/etc/php-fpm.d/victor.conf
COPY collect/ /var/www/collect/public/
COPY developers/ /var/www/developers/
COPY scripts/entrypoint.sh /usr/local/bin/pollution-entrypoint
COPY scripts/install_mybb.py /opt/pollution/install_mybb.py
COPY scripts/seed_forum.php /opt/pollution/seed_forum.php
COPY scripts/seed_databases.php /opt/pollution/seed_databases.php
COPY sql/init.sql /opt/pollution/init.sql
COPY flags/ /opt/pollution/flags/

RUN set -eux; \
    curl -fsSL https://codeload.github.com/mybb/mybb/tar.gz/c3c474a5b70f9fb4bb368b5b58c623b1c9e2fc16 -o /tmp/mybb.tar.gz; \
    mkdir -p /tmp/mybb-src; tar -xzf /tmp/mybb.tar.gz -C /tmp/mybb-src --strip-components=1; \
    cp -a /tmp/mybb-src/. /var/www/forum/; \
    rm -rf /tmp/mybb-src /tmp/mybb.tar.gz; \
    mv /var/www/forum/inc/config.default.php /var/www/forum/inc/config.php; \
    chown -R root:root /var/www/collect /var/www/developers /var/www/forum; \
    chown -R www-data:www-data /var/www/forum/uploads /var/www/forum/cache /var/www/forum/cache/themes /var/www/forum/install; \
    chown root:www-data /var/www/forum/inc /var/www/forum/inc/config.php; \
    chmod 0775 /var/www/forum/inc /var/www/forum/cache /var/www/forum/cache/themes /var/www/forum/uploads; \
    chmod 0664 /var/www/forum/inc/config.php; \
    touch /var/www/forum/inc/settings.php; \
    chown www-data:www-data /var/www/forum/inc/settings.php; \
    chmod 0664 /var/www/forum/inc/settings.php; \
    chmod 0755 /usr/local/bin/pollution-entrypoint; \
    chmod 0640 /opt/pollution/flags/web.txt /opt/pollution/flags/user.txt /opt/pollution/flags/root.txt; \
    chown root:root /opt/pollution/flags/*; \
    chown -R root:victor /home/victor/pollution_api; \
    chmod 0750 /home/victor/pollution_api; \
    find /home/victor/pollution_api -type f -exec chmod 0640 {} \;; \
    chmod 0755 /home/victor/pollution_api/index.js /home/victor/pollution_api/log.sh; \
    ln -sf /usr/local/bin/node /usr/bin/node; \
    printf '%s\n' 'developers_group:$apr1$MzKA5yXY$DwEz.jxW9USWo8.goD7jY1' > /var/www/developers/public/.htpasswd; \
    chown root:root /var/www/developers/public/.htpasswd; chmod 0644 /var/www/developers/.htpasswd; \
    rm -f /usr/local/etc/php-fpm.d/docker.conf /usr/local/etc/php-fpm.d/zz-docker.conf; \
    php-fpm -tt; \
    a2enmod proxy proxy_fcgi rewrite headers auth_basic authn_file; \
    a2dissite 000-default; \
    a2ensite pollution.conf; \
    php -r 'if (!extension_loaded("redis") || !extension_loaded("mysqli") || !function_exists("simplexml_load_string")) exit(1);'; \
    apache2ctl configtest; \
    rm -rf /var/lib/apt/lists/*

EXPOSE 22 80 6379
HEALTHCHECK --interval=15s --timeout=6s --start-period=180s --retries=8 CMD bash -ec 'curl -fsS -H "Host: collect.trytopwn.test" http://127.0.0.1/health.php | grep -qx ok && curl -fsS -H "Host: forum.collect.trytopwn.test" http://127.0.0.1/ >/dev/null && curl -fsS -u developers_group:r0cket -H "Host: developers.collect.trytopwn.test" http://127.0.0.1/health.php | grep -qx ok && mariadb-admin --protocol=socket -uroot ping --silent && REDISCLI_AUTH="COLLECTR3D1SPASS" redis-cli -h 127.0.0.1 ping | grep -qx PONG && pgrep -f "node /root/pollution_api/index.js" >/dev/null && pgrep -x sshd >/dev/null'
ENTRYPOINT ["/usr/local/bin/pollution-entrypoint"]
