FROM ubuntu:18.04 AS php-build
# Compile the pinned upstream PHP release; the retired Bionic PPA is no longer indexed.
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
ARG PHP_VERSION=7.3.33
ARG PHP_SOURCE_SHA256=166eaccde933381da9516a2b70ad0f447d7cec4b603d07b9a916032b215b90cc
RUN set -eux; \
    printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    apt-get install -y --no-install-recommends apache2 apache2-dev build-essential ca-certificates curl libssl-dev libxml2-dev xz-utils zlib1g-dev; \
    rm -f /usr/sbin/policy-rc.d; \
    a2dismod mpm_event; a2enmod mpm_prefork; \
    curl -fsSL "https://www.php.net/distributions/php-${PHP_VERSION}.tar.xz" -o /tmp/php.tar.xz; \
    echo "${PHP_SOURCE_SHA256}  /tmp/php.tar.xz" | sha256sum -c -; \
    mkdir -p /usr/src/php; \
    tar -xJf /tmp/php.tar.xz --strip-components=1 -C /usr/src/php; \
    cd /usr/src/php; \
    ./configure \
      --prefix=/usr \
      --with-apxs2=/usr/bin/apxs \
      --with-config-file-path=/etc/php/7.3/apache2 \
      --with-config-file-scan-dir=/etc/php/7.3/apache2/conf.d \
      --with-mysqli=mysqlnd \
      --with-pdo-mysql=mysqlnd \
      --with-openssl \
      --with-zlib \
      --enable-exif; \
    make -j"$(nproc)"; \
    mkdir -p /etc/apache2/mods-available; \
    make install; \
    install -D -m 0644 php.ini-production /opt/php-build/php.ini; \
    printf '%s\\n' 'mysqli.default_socket=/run/mysqld/mysqld.sock' 'pdo_mysql.default_socket=/run/mysqld/mysqld.sock' >> /opt/php-build/php.ini; \
    php -r 'if (PHP_VERSION !== "7.3.33") { exit(1); }'; \
    php -m | grep -qi '^exif$'; \
    php -m | grep -qi '^mysqli$'; \
    php -m | grep -qi '^pdo_mysql$'; \
    test -s /usr/lib/apache2/modules/libphp7.so; \
    rm -rf /var/lib/apt/lists/* /tmp/php.tar.xz /usr/src/php

FROM ubuntu:18.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
ARG MYSQL_PACKAGE_VERSION=5.7.42-0ubuntu0.18.04.1
COPY --from=php-build /usr/bin/php /usr/bin/php
COPY --from=php-build /usr/lib/apache2/modules/libphp7.so /usr/lib/apache2/modules/libphp7.so
COPY --from=php-build /opt/php-build/php.ini /etc/php/7.3/apache2/php.ini
RUN set -eux; \
    sed -i -e 's|security.ubuntu.com/ubuntu|archive.ubuntu.com/ubuntu|g' /etc/apt/sources.list; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    echo 'mysql-server-5.7 mysql-server/root_password password local-db-only' | debconf-set-selections; \
    echo 'mysql-server-5.7 mysql-server/root_password_again password local-db-only' | debconf-set-selections; \
    printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
    apt-get install -y --no-install-recommends \
      apache2 mysql-server-5.7=$MYSQL_PACKAGE_VERSION \
      openssh-server supervisor lshw util-linux procps iproute2 curl g++ \
      libxml2 libssl1.1 zlib1g; \
    rm -f /usr/sbin/policy-rc.d; \
    mkdir -p /run/sshd /run/mysqld /var/log/mysql /var/log/supervisor /var/run/apache2 /etc/php/7.3/apache2/conf.d; \
    printf '%s\n' 'LoadModule php7_module /usr/lib/apache2/modules/libphp7.so' > /etc/apache2/mods-available/php7.load; \
    printf '%s\n' '<FilesMatch "[.]php$">' '    SetHandler application/x-httpd-php' '</FilesMatch>' 'DirectoryIndex index.php index.html' > /etc/apache2/mods-available/php7.conf; \
    a2dismod mpm_event; a2enmod mpm_prefork php7 rewrite access_compat; a2dissite 000-default; \
    rm -rf /var/lib/apt/lists/*; \
    test "$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION.".".PHP_RELEASE_VERSION;')" = "7.3.33"; \
    php -m | grep -qi '^exif$'; \
    php -m | grep -qi '^mysqli$'; \
    php -m | grep -qi '^pdo_mysqlCOPY app/ /var/www/Magic/
COPY config/ /opt/magic-config/
COPY scripts/ /opt/magic/
COPY flags/ /opt/magic-flags/
RUN set -eux; \
    g++ -std=c++11 -O2 -Wall -Wextra -o /bin/sysinfo /opt/magic/sysinfo.cpp; strip /bin/sysinfo; \
    groupadd -f users; useradd -m -s /bin/bash theseus; usermod -aG users theseus; \
    echo 'theseus:Th3s3usW4sK1ng' | chpasswd; \
    install -o theseus -g theseus -m 0400 /opt/magic-flags/user.txt /home/theseus/user.txt; \
    install -o root -g root -m 0600 /opt/magic-flags/root.txt /root/root.txt; \
    install -d -o www-data -g www-data -m 0700 /var/www/Magic-private; \
    install -o www-data -g www-data -m 0400 /opt/magic-flags/web.txt /var/www/Magic-private/web.flag; \
    chown -R root:root /var/www/Magic; \
    install -d -o www-data -g www-data -m 0775 /var/www/Magic/images/uploads; \
    chown www-data:www-data /var/www/Magic/.htaccess; chmod 0755 /var/www/Magic/.htaccess; \
    chown root:users /bin/sysinfo; chmod 4750 /bin/sysinfo; \
    install -o root -g root -m 0600 /opt/magic/sysinfo.cpp /root/info.c; \
    cp /opt/magic-config/apache.conf /etc/apache2/sites-available/magic.conf; \
    cp /opt/magic-config/mysql.cnf /etc/mysql/mysql.conf.d/zz-magic.cnf; \
    cp /opt/magic-config/sshd_config /etc/ssh/sshd_config; \
    cp /opt/magic-config/supervisord.conf /etc/supervisor/supervisord.conf; \
    a2ensite magic; \
    test "$(stat -c '%U:%G:%a' /bin/sysinfo)" = "root:users:4750"; \
    rm -rf /opt/magic-flags; chmod 0700 /opt/magic
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/opt/magic/healthcheck.sh"]
WORKDIR /var/www/Magic
ENTRYPOINT ["/opt/magic/entrypoint.sh"]
; \
    php -i | grep -F 'mysqli.default_socket => /run/mysqld/mysqld.sock'; \
    php -i | grep -F 'pdo_mysql.default_socket => /run/mysqld/mysqld.sock'; \
    apache2ctl -t
COPY app/ /var/www/Magic/
COPY config/ /opt/magic-config/
COPY scripts/ /opt/magic/
COPY flags/ /opt/magic-flags/
RUN set -eux; \
    g++ -std=c++11 -O2 -Wall -Wextra -o /bin/sysinfo /opt/magic/sysinfo.cpp; strip /bin/sysinfo; \
    groupadd -f users; useradd -m -s /bin/bash theseus; usermod -aG users theseus; \
    echo 'theseus:Th3s3usW4sK1ng' | chpasswd; \
    install -o theseus -g theseus -m 0400 /opt/magic-flags/user.txt /home/theseus/user.txt; \
    install -o root -g root -m 0600 /opt/magic-flags/root.txt /root/root.txt; \
    install -d -o www-data -g www-data -m 0700 /var/www/Magic-private; \
    install -o www-data -g www-data -m 0400 /opt/magic-flags/web.txt /var/www/Magic-private/web.flag; \
    chown -R root:root /var/www/Magic; \
    install -d -o www-data -g www-data -m 0775 /var/www/Magic/images/uploads; \
    chown www-data:www-data /var/www/Magic/.htaccess; chmod 0755 /var/www/Magic/.htaccess; \
    chown root:users /bin/sysinfo; chmod 4750 /bin/sysinfo; \
    install -o root -g root -m 0600 /opt/magic/sysinfo.cpp /root/info.c; \
    cp /opt/magic-config/apache.conf /etc/apache2/sites-available/magic.conf; \
    cp /opt/magic-config/mysql.cnf /etc/mysql/mysql.conf.d/zz-magic.cnf; \
    cp /opt/magic-config/sshd_config /etc/ssh/sshd_config; \
    cp /opt/magic-config/supervisord.conf /etc/supervisor/supervisord.conf; \
    a2ensite magic; \
    test "$(stat -c '%U:%G:%a' /bin/sysinfo)" = "root:users:4750"; \
    rm -rf /opt/magic-flags; chmod 0700 /opt/magic
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/opt/magic/healthcheck.sh"]
WORKDIR /var/www/Magic
ENTRYPOINT ["/opt/magic/entrypoint.sh"]
