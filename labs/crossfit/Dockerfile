# syntax=docker/dockerfile:1.7

FROM composer:2.8 AS shellcommand-deps
WORKDIR /build
COPY send_updates/composer.json ./composer.json
RUN composer update --no-dev --prefer-dist --no-interaction --no-progress --no-scripts \
 && composer validate --no-check-publish

FROM debian:bookworm-slim AS dbmsg-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libc6-dev libmariadb-dev libzip-dev libssl-dev \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY dbmsg/dbmsg.c ./dbmsg.c
RUN gcc -O2 -Wall -Wextra -Wno-deprecated-declarations -I/usr/include/mariadb -o /dbmsg dbmsg.c -lmariadb -lzip -lcrypto

FROM debian:bookworm-slim AS runtime
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php8.2 \
      php8.2-cli php8.2-mysql php8.2-mbstring php8.2-xml php8.2-curl php8.2-zip \
      mariadb-server mariadb-client libmariadb3 libzip4 \
      vsftpd libpam-mysql \
      openssh-server cron supervisor tini util-linux \
      chromium chromium-driver python3 python3-selenium \
      bsd-mailx curl ca-certificates openssl iproute2 procps \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
 && a2enmod rewrite headers php8.2 \
 && a2dissite 000-default \
 && groupadd --gid 1000 isaac \
 && groupadd --gid 1004 hank \
 && groupadd --gid 1005 admins \
 && groupadd --gid 1006 sitefiles \
 && groupadd --gid 1007 reviewbot \
 && groupadd --gid 1008 ftpvirtual \
 && (getent group ftp >/dev/null || groupadd --system ftp) \
 && useradd --uid 1000 --gid isaac --create-home --home-dir /home/isaac --shell /bin/bash --groups admins,ftp,sitefiles isaac \
 && useradd --uid 1004 --gid hank --create-home --home-dir /home/hank --shell /bin/bash --groups admins,sitefiles hank \
 && useradd --system --home-dir /srv/ftp --create-home --shell /usr/sbin/nologin --gid ftp ftpadm \
 && useradd --system --home-dir /var/www --no-create-home --shell /usr/sbin/nologin --gid ftpvirtual ftpvirtual \
 && useradd --system --home-dir /var/lib/reviewbot --create-home --shell /usr/sbin/nologin --gid reviewbot reviewbot \
 && usermod -aG reviewbot,sitefiles www-data \
 && mkdir -p /run/mysqld /run/sshd /run/supervisor /run/crossfit/queue \
      /var/www/gym /var/www/ftp/public /var/www/development-test \
      /srv/ftp/messages /etc/vsftpd_user_conf /var/lib/reviewbot/profile \
      /var/backups/mariadb /opt/crossfit/flags /opt/crossfit/sql /opt/crossfit/bot /opt/crossfit/scripts \
      /opt/ironpulse/flags /var/log/crossfit /home/isaac/send_updates/includes /etc/ansible/playbooks \
      /root/.ssh \
 && chown mysql:mysql /run/mysqld /var/lib/mysql \
 && chown root:reviewbot /run/crossfit && chmod 0775 /run/crossfit \
 && chown www-data:reviewbot /run/crossfit/queue && chmod 2770 /run/crossfit/queue \
 && chown reviewbot:reviewbot /var/lib/reviewbot /var/lib/reviewbot/profile \
 && chown root:ftp /srv/ftp && chmod 0755 /srv/ftp \
 && chown isaac:ftp /srv/ftp/messages && chmod 2775 /srv/ftp/messages \
 && chown root:root /var/www && chmod 0755 /var/www \
 && chown ftpvirtual:www-data /var/www/development-test && chmod 2775 /var/www/development-test \
 && chown root:sitefiles /var/www/gym && chmod 0750 /var/www/gym \
 && chown root:www-data /var/www/ftp && chmod 0750 /var/www/ftp \
 && chown root:admins /var/local && chmod 0775 /var/local \
 && chown root:root /var/backups/mariadb && chmod 0700 /var/backups/mariadb \
 && touch /var/backups/mariadb/comments.zip \
 && chown root:root /var/backups/mariadb/comments.zip && chmod 0600 /var/backups/mariadb/comments.zip \
 && chown isaac:admins /home/isaac && chmod 0750 /home/isaac

COPY config/apache-vhosts.conf /etc/apache2/sites-available/crossfit.conf
COPY config/vsftpd.conf /etc/vsftpd.conf
COPY config/pam-vsftpd /etc/pam.d/vsftpd
COPY config/vsftpd-user-conf/ftpadm /etc/vsftpd_user_conf/ftpadm
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/crossfit.conf
COPY config/mariadb.cnf /etc/mysql/mariadb.conf.d/99-crossfit.cnf
COPY config/cron /etc/cron.d/crossfit
COPY config/ansible-playbook.yml /etc/ansible/playbooks/adduser_hank.yml
COPY sql/init.sql /opt/crossfit/sql/init.sql
COPY site/gym/ /var/www/gym/
COPY site/ftp/public/ /var/www/ftp/public/
COPY site/development-test/ /var/www/development-test/
COPY bot/review.py /opt/crossfit/bot/review.py
COPY scripts/entrypoint.sh /opt/crossfit/scripts/entrypoint.sh
COPY scripts/healthcheck.sh /opt/crossfit/scripts/healthcheck.sh
COPY send_updates/ /home/isaac/send_updates/
COPY --from=shellcommand-deps /build/vendor /home/isaac/send_updates/vendor
COPY --from=shellcommand-deps /build/composer.lock /home/isaac/send_updates/composer.lock
COPY --from=dbmsg-build /dbmsg /bin/dbmsg
COPY flags/web.txt /opt/crossfit/flags/web.txt
COPY flags/user.txt /opt/crossfit/flags/user.txt
COPY flags/root.txt /opt/crossfit/flags/root.txt

RUN set -eu; \
    a2ensite crossfit; \
    chown root:root /opt/crossfit/scripts /opt/crossfit/sql /opt/crossfit/flags; \
    chmod 0700 /opt/crossfit/scripts /opt/crossfit/sql /opt/crossfit/flags; \
    chmod 0700 /opt/crossfit/scripts/entrypoint.sh /opt/crossfit/scripts/healthcheck.sh; \
    chown root:root /opt/crossfit/sql/init.sql; chmod 0600 /opt/crossfit/sql/init.sql; \
    chown reviewbot:reviewbot /opt/crossfit/bot /opt/crossfit/bot/review.py; \
    chmod 0700 /opt/crossfit/bot; chmod 0400 /opt/crossfit/bot/review.py; \
    chown -R root:sitefiles /var/www/gym; \
    find /var/www/gym -type d -exec chmod 0750 {} \;; \
    find /var/www/gym -type f -exec chmod 0640 {} \;; \
    chown -R root:www-data /var/www/ftp; \
    find /var/www/ftp -type d -exec chmod 0750 {} \;; \
    find /var/www/ftp -type f -exec chmod 0640 {} \;; \
    chown -R ftpvirtual:www-data /var/www/development-test; \
    chmod 2775 /var/www/development-test; \
    chown isaac:admins /home/isaac/send_updates; chmod 0750 /home/isaac/send_updates; \
    chown isaac:admins /home/isaac/send_updates/send_updates.php /home/isaac/send_updates/composer.json /home/isaac/send_updates/composer.lock; \
    chmod 0640 /home/isaac/send_updates/send_updates.php /home/isaac/send_updates/composer.json /home/isaac/send_updates/composer.lock; \
    chown -R isaac:isaac /home/isaac/send_updates/includes /home/isaac/send_updates/vendor; \
    chmod 0700 /home/isaac/send_updates/includes /home/isaac/send_updates/vendor; \
    find /home/isaac/send_updates/includes /home/isaac/send_updates/vendor -type d -exec chmod 0700 {} \;; \
    find /home/isaac/send_updates/includes /home/isaac/send_updates/vendor -type f -exec chmod 0600 {} \;; \
    chown root:root /etc/pam.d/vsftpd /etc/cron.d/crossfit /etc/ssh/sshd_config /etc/ansible/playbooks/adduser_hank.yml /bin/dbmsg; \
    chmod 0644 /etc/pam.d/vsftpd /etc/cron.d/crossfit /etc/ssh/sshd_config /etc/ansible/playbooks/adduser_hank.yml; \
    chmod 0755 /bin/dbmsg; \
    chown root:root /opt/crossfit/flags/root.txt /opt/crossfit/flags/user.txt /opt/crossfit/flags/web.txt; \
    chmod 0600 /opt/crossfit/flags/root.txt /opt/crossfit/flags/user.txt /opt/crossfit/flags/web.txt; \
    touch /var/log/crossfit/review.log; chown reviewbot:reviewbot /var/log/crossfit/review.log; \
    touch /var/log/crossfit/dbmsg.log; chown root:root /var/log/crossfit/dbmsg.log; chmod 0600 /var/log/crossfit/dbmsg.log; \
    php -l /var/www/gym/blog-single.php; \
    php -l /var/www/ftp/public/bootstrap.php; \
    php -l /home/isaac/send_updates/send_updates.php; \
    python3 -m py_compile /opt/crossfit/bot/review.py; \
    rm -rf /usr/share/doc/* /usr/share/man/* /usr/share/locale/*

EXPOSE 21/tcp 22/tcp 80/tcp 60000-60010/tcp
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=3 CMD ["/opt/crossfit/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini","--","/opt/crossfit/scripts/entrypoint.sh"]
