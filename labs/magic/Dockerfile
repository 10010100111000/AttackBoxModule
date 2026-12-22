FROM ubuntu:18.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
ARG PHP_PACKAGE_VERSION=7.3.33-5+ubuntu18.04.1+deb.sury.org+1
ARG MYSQL_PACKAGE_VERSION=5.7.42-0ubuntu0.18.04.1
RUN set -eux; \
    sed -i -e 's|archive.ubuntu.com/ubuntu|old-releases.ubuntu.com/ubuntu|g' -e 's|security.ubuntu.com/ubuntu|old-releases.ubuntu.com/ubuntu|g' /etc/apt/sources.list; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    apt-get install -y --no-install-recommends software-properties-common ca-certificates gnupg; \
    add-apt-repository -y ppa:ondrej/php; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    echo 'mysql-server-5.7 mysql-server/root_password password local-db-only' | debconf-set-selections; \
    echo 'mysql-server-5.7 mysql-server/root_password_again password local-db-only' | debconf-set-selections; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
    apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php7.3=$PHP_PACKAGE_VERSION \
      php7.3-cli=$PHP_PACKAGE_VERSION php7.3-mysql=$PHP_PACKAGE_VERSION \
      mysql-server-5.7=$MYSQL_PACKAGE_VERSION \
      openssh-server supervisor lshw util-linux procps iproute2 curl g++; \
    rm -f /usr/sbin/policy-rc.d; \
    a2enmod php7.3 rewrite access_compat; a2dissite 000-default; phpenmod exif; \
    mkdir -p /run/sshd /run/mysqld /var/log/mysql /var/log/supervisor; \
    rm -rf /var/lib/apt/lists/*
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
    rm -rf /opt/magic-flags; chmod 0700 /opt/magic; \
    cp /opt/magic-config/apache.conf /etc/apache2/sites-available/magic.conf; \
    cp /opt/magic-config/mysql.cnf /etc/mysql/mysql.conf.d/zz-magic.cnf; \
    cp /opt/magic-config/sshd_config /etc/ssh/sshd_config; \
    cp /opt/magic-config/supervisord.conf /etc/supervisor/supervisord.conf; \
    a2ensite magic; \
    test "$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;')" = "7.3"; \
    test "$(mysqldump --version | sed -n 's/.*Distrib \\([0-9.]*\\).*/\\1/p')" = "5.7.42"
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/opt/magic/healthcheck.sh"]
WORKDIR /var/www/Magic
ENTRYPOINT ["/opt/magic/entrypoint.sh"]
