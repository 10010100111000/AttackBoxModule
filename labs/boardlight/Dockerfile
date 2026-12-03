# syntax=docker/dockerfile:1.6
# Original HTB BoardLight core: Dolibarr 17.0.0 / Ubuntu 20.04 / PHP 7.4.
# Intentionally vulnerable training environment: never expose outside the isolated lab.
FROM ubuntu:20.04 AS upstream
ENV DEBIAN_FRONTEND=noninteractive
ARG DOLIBARR_VERSION=17.0.0
ARG DOLIBARR_DOCKER_COMMIT=eaf54ac664ca0500c9ee173f132bed3f78d3dc38
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates tar \
 && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /source /upstream-scripts \
 && curl -fSL --retry 3 "https://github.com/Dolibarr/dolibarr/archive/refs/tags/${DOLIBARR_VERSION}.tar.gz" \
    | tar xz -C /source --strip-components=1 \
 && test -f /source/htdocs/website/index.php \
 && curl -fSL --retry 3 "https://raw.githubusercontent.com/Dolibarr/dolibarr-docker/${DOLIBARR_DOCKER_COMMIT}/docker-run.sh" \
    -o /upstream-scripts/docker-run.sh \
 && curl -fSL --retry 3 "https://raw.githubusercontent.com/Dolibarr/dolibarr-docker/${DOLIBARR_DOCKER_COMMIT}/docker-init.php" \
    -o /upstream-scripts/docker-init.php

FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive \
    PHP_INI_DIR=/etc/php/7.4/apache2 \
    PHP_INI_DATE_TIMEZONE=UTC PHP_INI_MEMORY_LIMIT=256M \
    PHP_INI_UPLOAD_MAX_FILESIZE=20M PHP_INI_POST_MAX_SIZE=22M PHP_INI_ALLOW_URL_FOPEN=0 \
    DOLI_VERSION=17.0.0 DOLI_INSTALL_AUTO=1 DOLI_INIT_DEMO=0 DOLI_PROD=1 \
    DOLI_DB_TYPE=mysqli DOLI_DB_HOST=127.0.0.1 DOLI_DB_HOST_PORT=3306 \
    DOLI_DB_NAME=dolibarr DOLI_DB_USER=dolibarr \
    DOLI_DB_PASSWORD='serverfun2$2023!!' \
    DOLI_ADMIN_LOGIN=admin DOLI_ADMIN_PASSWORD=admin \
    DOLI_INSTANCE_UNIQUE_ID=bd117000000000000000000000000001 \
    DOLI_AUTH=dolibarr DOLI_CRON=0 DOLI_DB_SSL=false \
    DOLI_COMPANY_NAME="BoardLight Cybersecurity" DOLI_COMPANY_COUNTRYCODE=US \
    DOLI_ENABLE_MODULES=Societe,Product,Commande,Facture,Stock,Website \
    DOLI_URL_ROOT=http://crm.boardlight.trytopwn.test \
    WWW_USER_ID=33 WWW_GROUP_ID=33
RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-php7.4 php7.4-cli php7.4-mysql php7.4-gd \
    php7.4-curl php7.4-mbstring php7.4-xml php7.4-zip php7.4-intl \
    php7.4-soap php7.4-opcache php7.4-tidy \
    mariadb-server mariadb-client openssh-server enlightenment \
    tini curl ca-certificates \
 && a2enmod rewrite headers \
 && a2dismod status \
 && a2dismod -f autoindex \
 && a2disconf serve-cgi-bin \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /var/lib/mysql/* \
 && mkdir -p /run/sshd /var/www/html /var/www/documents /var/www/scripts/before-starting.d \
             /var/www/site /var/lib/boardlight /usr/local/share/boardlight \
 && ln -s /var/www/html /var/www/htdocs
COPY --from=upstream --chown=www-data:www-data /source/htdocs/ /var/www/html/
COPY --from=upstream --chown=www-data:www-data /source/scripts/ /var/www/scripts/
COPY --from=upstream /upstream-scripts/docker-run.sh /usr/local/bin/docker-run.sh
COPY --from=upstream /upstream-scripts/docker-init.php /var/www/scripts/docker-init.php
# The stock Docker launcher disables PHP command-execution functions in production.
# Deliberately retain the upstream application's real PHP behavior in this isolated CVE lab.
RUN sed -i '/^disable_functions = pcntl_alarm/d' /usr/local/bin/docker-run.sh \
 && chmod 0755 /usr/local/bin/docker-run.sh \
 && a2dissite 000-default
COPY config/apache.conf /etc/apache2/sites-available/boardlight.conf
COPY config/sshd.conf /etc/ssh/sshd_config.d/boardlight.conf
COPY scripts/entrypoint.sh /usr/local/bin/boardlight-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/boardlight-healthcheck
COPY site/ /var/www/site/
COPY scripts/seed.php /var/www/scripts/before-starting.d/90-boardlight-seed.php
COPY flags/web.txt /var/lib/boardlight/web.txt
COPY flags/user.txt /home/larissa-user-flag.tmp
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    a2ensite boardlight; \
    useradd -m -s /bin/bash larissa; \
    usermod -aG adm larissa; \
    echo 'larissa:serverfun2$2023!!' | chpasswd; \
    for d in Desktop Documents Downloads Music Pictures Public Templates Videos; do mkdir -p "/home/larissa/$d"; done; \
    mv /home/larissa-user-flag.tmp /home/larissa/user.txt; \
    chown -R larissa:larissa /home/larissa; \
    chown root:www-data /var/lib/boardlight /var/lib/boardlight/web.txt; \
    chmod 0750 /var/lib/boardlight; \
    chmod 0640 /var/lib/boardlight/web.txt; \
    chmod 0600 /home/larissa/user.txt /root/root.txt; \
    chown root:root /root/root.txt; \
    chown -R root:root /var/www/site; \
    chmod -R a+rX /var/www/site; \
    chown www-data:www-data /var/www/html/conf /var/www/documents; \
    chmod 0755 /usr/local/bin/boardlight-entrypoint /usr/local/bin/boardlight-healthcheck; \
    chmod 0644 /etc/ssh/sshd_config.d/boardlight.conf; \
    test -x /usr/lib/x86_64-linux-gnu/enlightenment/utils/enlightenment_sys; \
    chown root:larissa /usr/lib/x86_64-linux-gnu/enlightenment/utils/enlightenment_sys; \
    chmod 4750 /usr/lib/x86_64-linux-gnu/enlightenment/utils/enlightenment_sys; \
    php -v | grep -q 'PHP 7.4'; \
    php -m | grep -q '^mysqli$'; \
    php -m | grep -q '^gd$'
WORKDIR /var/www/html
EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=6s --start-period=240s --retries=12 \
    CMD ["/usr/local/bin/boardlight-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/boardlight-entrypoint"]
CMD ["/usr/sbin/apache2ctl","-D","FOREGROUND"]
