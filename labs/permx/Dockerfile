# syntax=docker/dockerfile:1.7
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php8.1 php8.1-cli php8.1-mysql \
      php8.1-mbstring php8.1-xml php8.1-curl \
      mariadb-server mariadb-client openssh-server sudo supervisor cron acl \
      curl ca-certificates procps iproute2 tini; \
    a2enmod rewrite headers php8.1; \
    a2dissite 000-default >/dev/null 2>&1 || true; \
    rm -rf /var/lib/mysql/* /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    install -d -o mysql -g mysql -m 0700 /var/lib/mysql; \
    install -d -o root -g root -m 0755 /run/sshd /run/mysqld /var/www/html /var/www/chamilo /var/www/.private /opt/permx /root/backup

COPY config/000-permx-default.conf /etc/apache2/sites-available/000-permx-default.conf
COPY config/001-permx.conf /etc/apache2/sites-available/001-permx.conf
COPY config/002-lms.conf /etc/apache2/sites-available/002-lms.conf
COPY config/50-permx.cnf /etc/mysql/mariadb.conf.d/50-permx.cnf
COPY config/php.ini /etc/php/8.1/apache2/conf.d/99-permx.ini
COPY config/php.ini /etc/php/8.1/cli/conf.d/99-permx.ini
COPY config/sshd.conf /etc/ssh/sshd_config.d/99-permx.conf
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/permx-cleanup /etc/cron.d/permx-cleanup

COPY app/html/ /var/www/html/
COPY app/chamilo/ /var/www/chamilo/
COPY scripts/ /opt/permx/scripts/
COPY system/acl.sh /opt/acl.sh
COPY system/reset.sh /opt/permx/reset.sh

RUN --mount=type=bind,source=flags/www_data.txt,target=/tmp/permx-www-data.txt,ro \
    --mount=type=bind,source=flags/user.txt,target=/tmp/permx-user.txt,ro \
    --mount=type=bind,source=flags/root.txt,target=/tmp/permx-root.txt,ro \
    set -eux; \
    a2ensite 000-permx-default 001-permx 002-lms; \
    if getent passwd 1000 >/dev/null; then \
      existing_user="$(getent passwd 1000 | cut -d: -f1)"; \
      userdel --remove "$existing_user" || true; \
    fi; \
    if getent group 1000 >/dev/null; then \
      existing_group="$(getent group 1000 | cut -d: -f1)"; \
      groupdel "$existing_group" || true; \
    fi; \
    groupadd --gid 1000 mtz; \
    useradd --create-home --uid 1000 --gid 1000 --shell /bin/bash mtz; \
    chown -R mtz:mtz /home/mtz; \
    chmod 0750 /home/mtz; \
    usermod --password '$6$permxaclsalt$oyK7sOPXsKa9o5/f.ypC9bkvcfdGdGpFqs64I3vK.utQx31vIqStCyJabSRo04yC/BqMfQK3/KJCtgbn/Ld9K/' mtz; \
    install -d -o www-data -g www-data -m 0700 /var/www/.private; \
    install -o www-data -g www-data -m 0400 /tmp/permx-www-data.txt /var/www/.private/service.flag; \
    install -o root -g mtz -m 0440 /tmp/permx-user.txt /home/mtz/user.txt; \
    install -o root -g root -m 0600 /tmp/permx-root.txt /root/root.txt; \
    chmod 0700 /root; \
    printf '\nmtz ALL=(ALL) NOPASSWD: /opt/acl.sh\n' >> /etc/sudoers; \
    visudo -cf /etc/sudoers; \
    chown root:root /opt/acl.sh /opt/permx/reset.sh; \
    chmod 0755 /opt/acl.sh /opt/permx/reset.sh; \
    chmod 0644 /etc/cron.d/permx-cleanup; \
    chown -R root:root /var/www/chamilo; \
    chown -R www-data:www-data /var/www/chamilo/main/inc/lib/javascript/bigupload/files /var/www/chamilo/var/tmp; \
    chown -R root:root /var/www/html; \
    chmod -R u+rwX,go+rX /var/www/html /var/www/chamilo; \
    chown root:www-data /var/www/chamilo/app/config/configuration.php; \
    chmod 0640 /var/www/chamilo/app/config/configuration.php; \
    chmod 0775 /var/www/chamilo/main/inc/lib/javascript/bigupload/files /var/www/chamilo/var/tmp; \
    install -o root -g root -m 0600 /etc/passwd /root/backup/passwd; \
    install -o root -g root -m 0600 /etc/shadow /root/backup/shadow; \
    install -o root -g root -m 0440 /etc/sudoers /root/backup/sudoers; \
    install -o root -g root -m 0644 /etc/crontab /root/backup/crontab; \
    install -o root -g root -m 0644 /etc/cron.d/permx-cleanup /root/backup/permx-cleanup; \
    touch /var/log/php_errors.log; \
    chown www-data:www-data /var/log/php_errors.log; \
    chmod 0664 /var/log/php_errors.log; \
    chmod +x /opt/permx/scripts/entrypoint.sh /opt/permx/scripts/healthcheck.sh; \
    php -v | grep -q 'PHP 8.1'; \
    php -l /var/www/chamilo/main/inc/lib/javascript/bigupload/inc/bigUpload.php; \
    apache2ctl configtest

EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=6s --start-period=120s --retries=8 \
    CMD ["/opt/permx/scripts/healthcheck.sh"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/opt/permx/scripts/entrypoint.sh"]
