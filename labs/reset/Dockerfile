FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
RUN if [ -f /etc/apt/sources.list.d/ubuntu.sources ]; then sed -i 's/^Components: .*/Components: main restricted universe multiverse/' /etc/apt/sources.list.d/ubuntu.sources; fi && apt-get update && apt-get install -y --no-install-recommends apache2 libapache2-mod-php php-cli php-sqlite3 openssh-server sudo nano tmux supervisor tini rsyslog rsh-server openbsd-inetd sqlite3 curl ca-certificates netcat-openbsd procps iproute2 && rm -rf /var/lib/apt/lists/*
COPY app/ /var/www/html/
COPY config/ /opt/reset/config/
COPY scripts/ /opt/reset/scripts/
COPY flags/web.txt /opt/reset/web-flag.txt
COPY flags/user.txt /opt/reset/seed/user.txt
COPY flags/root.txt /opt/reset/seed/root.txt
COPY secrets/sadm-password /root/.sadm-password
RUN chmod 0755 /opt/reset/scripts/*.sh && chmod 0600 /root/.sadm-password && /opt/reset/scripts/build-setup.sh && php -l /var/www/html/index.php && php -l /var/www/html/reset_password.php && php -l /var/www/html/dashboard.php && php -l /var/www/html/private_34eee5d2/db.php && php -l /opt/reset/scripts/init_db.php
EXPOSE 22 80 512 513 514
HEALTHCHECK --interval=20s --timeout=8s --start-period=45s --retries=5 CMD ["/opt/reset/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/opt/reset/scripts/entrypoint.sh"]
