# syntax=docker/dockerfile:1.7
FROM node:16.20.2-bullseye-slim AS node-deps
WORKDIR /opt/pollution_api
COPY node/package.json ./package.json
RUN npm install --omit=dev --no-audit --no-fund \
 && npm cache clean --force

FROM php:8.1.28-fpm-bullseye
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Etc/UTC \
    APACHE_RUN_DIR=/var/run/apache2 \
    APACHE_LOCK_DIR=/var/lock/apache2 \
    APACHE_LOG_DIR=/var/log/apache2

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
      libfcgi-bin curl ca-certificates unzip python3 python3-requests \
      procps cron netcat-openbsd iproute2; \
    rm -rf /var/lib/apt/lists/*; \
    rm -f /etc/apt/apt.conf.d/99snapshot /usr/sbin/policy-rc.d

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends libcurl4-openssl-dev libonig-dev libxml2-dev; \
    docker-php-ext-install mysqli pdo_mysql xml curl mbstring; \
    pecl install redis-5.3.7; \
    docker-php-ext-enable redis; \
    rm -rf /tmp/pear /var/lib/apt/lists/*

FROM node-deps AS node-runtime
FROM php:8.1.28-fpm-bullseye AS runtime
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC

# Runtime packages are installed from the same dated Bullseye snapshot as the
# original target family. PHP 8.1 is pinned by the official PHP base image.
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
      libfcgi-bin curl ca-certificates unzip python3 python3-requests \
      procps cron netcat-openbsd iproute2; \
    rm -rf /var/lib/apt/lists/*; \
    rm -f /etc/apt/apt.conf.d/99snapshot /usr/sbin/policy-rc.d; \
    docker-php-ext-install mysqli pdo_mysql xml curl mbstring; \
    pecl install redis-5.3.7; \
    docker-php-ext-enable redis; \
    groupadd --gid 1000 victor; \
    useradd --uid 1000 --gid 1000 --create-home --home-dir /home/victor --shell /bin/bash victor; \
    install -d -o root -g root -m 0755 /run/sshd /run/php; \
    install -d -o victor -g victor -m 0750 /home/victor/.ssh; \
    install -d -o root -g victor -m 0750 /home/victor/pollution_api; \
    install -d -o root -g root -m 0700 /root/pollution_api; \
    install -d -o root -g root -m 0700 /var/lib/pollution/flags; \
    install -d -o www-data -g www-data -m 0775 /var/www/forum/uploads /var/www/forum/cache /var/www/forum/cache/themes; \
    install -d -o root -g www-data -m 0775 /var/www/forum/inc; \
    install -d -o root -g root -m 0755 /var/www/collect /var/www/developers /var/www/developers/public; \
    ln -sf /home/victor/pollution_api /root/pollution_api; \
    ssh-keygen -A

COPY --from=node-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=node-deps /opt/pollution_api/node_modules /home/victor/pollution_api/node_modules
COPY node/ /home/victor/pollution_api/
COPY config/apache-vhosts.conf /etc/apache2/sites-available/pollution.conf
COPY config/redis.conf /etc/redis/redis.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/www.conf /usr/local/etc/php-fpm.d/www.conf
COPY config/victor.conf /usr/local/etc/php-fpm.d/victor.conf
COPY collect/ /var/www/collect/
COPY developers/ /var/www/developers/
COPY scripts/entrypoint.sh /usr/local/bin/pollution-entrypoint
COPY scripts/install_mybb.py /opt/pollution/install_mybb.py
COPY scripts/seed_forum.php /opt/pollution/seed_forum.php
COPY sql/init.sql /opt/pollution/init.sql
COPY flags/ /opt/pollution/flags/

ARG FLAG_RELEASE=0.1.0
RUN set -eux; \
    curl -fsSL https://github.com/mybb/mybb/releases/download/mybb_1832/mybb_1832.zip -o /tmp/mybb.zip; \
    echo '681ead02fdc2bdfbd526d7d94360e28c2595275f622211ee26bdc0aa9bf3f9bd  /tmp/mybb.zip' | sha256sum -c -; \
    mkdir -p /tmp/mybb; unzip -q /tmp/mybb.zip -d /tmp/mybb; \
    cp -a /tmp/mybb/Upload/. /var/www/forum/; \
    rm -rf /tmp/mybb /tmp/mybb.zip; \
    mv /var/www/forum/inc/config.default.php /var/www/forum/inc/config.php; \
    chown -R root:root /var/www/collect /var/www/developers /var/www/forum; \
    chown -R www-data:www-data /var/www/forum/uploads /var/www/forum/cache /var/www/forum/cache/themes /var/www/forum/inc; \
    chmod 0775 /var/www/forum/inc /var/www/forum/cache /var/www/forum/cache/themes /var/www/forum/uploads; \
    chmod 0644 /usr/local/bin/pollution-entrypoint; \
    chmod 0755 /usr/local/bin/pollution-entrypoint; \
    chmod 0640 /opt/pollution/flags/web.txt /opt/pollution/flags/user.txt /opt/pollution/flags/root.txt; \
    chown root:root /opt/pollution/flags/*; \
    chmod 0644 /home/victor/pollution_api/package.json /home/victor/pollution_api/index.js /home/victor/pollution_api/db.js; \
    chown -R root:victor /home/victor/pollution_api; \
    chmod 0750 /home/victor/pollution_api; \
    a2enmod proxy proxy_fcgi rewrite headers auth_basic authn_file; \
    a2dissite 000-default; \
    a2ensite pollution.conf; \
    php -r 'if (!extension_loaded("redis") || !extension_loaded("mysqli") || !function_exists("simplexml_load_string")) exit(1);'; \
    apache2ctl configtest; \
    rm -rf /var/lib/apt/lists/*

EXPOSE 22 80 6379
HEALTHCHECK --interval=15s --timeout=6s --start-period=90s --retries=5 CMD bash -ec 'curl -fsS -H "Host: collect.htb" http://127.0.0.1/health.php | grep -qx ok && curl -fsS -H "Host: forum.collect.htb" http://127.0.0.1/ >/dev/null && curl -fsS -u developers_group:r0cket -H "Host: developers.collect.htb" http://127.0.0.1/health.php | grep -qx ok && mariadb-admin --protocol=socket -uroot ping --silent && REDISCLI_AUTH="COLLECTR3D1SPASS" redis-cli -h 127.0.0.1 ping | grep -qx PONG && pgrep -f "node /home/victor/pollution_api/index.js" >/dev/null && pgrep -x sshd >/dev/null'
ENTRYPOINT ["/usr/local/bin/pollution-entrypoint"]
