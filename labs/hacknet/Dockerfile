FROM debian:12-slim AS python-builder
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-venv python3-dev build-essential pkg-config default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 libmariadb3 mariadb-server-core mariadb-client nginx openssh-server \
      cron gnupg ca-certificates curl procps tini openssl sudo \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /var/lib/mysql/* \
      /usr/share/doc/* /usr/share/man/* /usr/share/info/* /usr/share/locale/*

COPY --from=python-builder /opt/venv /opt/venv
COPY requirements.txt manage.py /var/www/HackNet/
COPY HackNet/ /var/www/HackNet/HackNet/
COPY SocialNetwork/ /var/www/HackNet/SocialNetwork/
COPY SocialNetwork/static/avatar.svg /var/www/HackNet/media/avatar.svg
COPY config/seed.json /root/hacknet-seed.json
COPY archive/create.sql /usr/local/share/hacknet/archive/base-messages.sql
COPY archive/add_followup.sql /usr/local/share/hacknet/archive/add_followup.sql
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/mariadb.cnf /etc/mysql/mariadb.conf.d/60-hacknet.cnf
COPY scripts/entrypoint.sh /usr/local/bin/hacknet-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/hacknet-healthcheck
COPY scripts/setup-archives.sh /usr/local/bin/hacknet-setup-archives
COPY flags/user.txt /home/mikey/user.txt
COPY flags/root.txt /root/root.txt
COPY flags/sandy.txt /root/.hacknet-sandy-flag
COPY flags/backup.txt /root/.hacknet-backup-flag

RUN set -eux; \
    getent group mysql >/dev/null 2>&1 || groupadd --system mysql; \
    getent passwd mysql >/dev/null 2>&1 || useradd --system --gid mysql --home-dir /nonexistent --shell /usr/sbin/nologin mysql; \
    groupadd --gid 1001 sandy; \
    useradd --uid 1000 --create-home --shell /bin/bash mikey; \
    useradd --uid 1001 --create-home --gid sandy --groups www-data --shell /bin/bash sandy; \
    passwd -l mikey; \
    passwd -l sandy; \
    chown mikey:mikey /home/mikey; chmod 0700 /home/mikey; \
    touch /home/mikey/.sudo_as_admin_successful; chown mikey:mikey /home/mikey/.sudo_as_admin_successful; chmod 0644 /home/mikey/.sudo_as_admin_successful; \
    ln -s /dev/null /home/mikey/.bash_history; \
    ln -s /dev/null /home/mikey/.mysql_history; \
    ln -s /dev/null /home/mikey/.python_history; \
    chown sandy:sandy /home/sandy; chmod 0700 /home/sandy; \
    chmod 0600 /root/.hacknet-sandy-flag; \
    install -d -o sandy -g sandy -m 0700 /home/sandy/.local/share/.cache; \
    install -o sandy -g sandy -m 0400 /root/.hacknet-sandy-flag /home/sandy/.local/share/.cache/assessment.marker; \
    rm -f /root/.hacknet-sandy-flag; \
    chown -R sandy:sandy /home/sandy/.local; find /home/sandy/.local -type d -exec chmod 0700 {} +; \
    install -d -o mikey -g mikey -m 0700 /home/mikey/.ssh; \
    install -d -o sandy -g www-data -m 0755 /home/sandy/.ssh; \
    chown root:mikey /home/mikey/user.txt; chmod 0640 /home/mikey/user.txt; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    install -d -o sandy -g www-data -m 0777 /var/tmp/django_cache; \
    install -d -o sandy -g www-data -m 0775 /var/www/HackNet/media; \
    install -d -o sandy -g sandy -m 0755 /var/www/HackNet/backups; \
    chown -R root:www-data /var/www/HackNet; \
    find /var/www/HackNet -type d -exec chmod 0755 {} +; \
    find /var/www/HackNet -type f -exec chmod 0644 {} +; \
    chmod 0755 /var/www/HackNet; \
    chown -R sandy:www-data /var/www/HackNet/media; \
    install -d -o sandy -g www-data -m 0755 /var/www/HackNet/media/avatars; \
    chown -R sandy:sandy /var/www/HackNet/backups; \
    chmod 0775 /var/www/HackNet/media; \
    chmod 0755 /var/www/HackNet/backups; \
    install -d -o root -g root -m 0700 /usr/local/share/hacknet/archive; \
    chmod 0600 /usr/local/share/hacknet/archive/*.sql; \
    chown root:root /root/hacknet-seed.json /root/.hacknet-backup-flag; chmod 0600 /root/hacknet-seed.json /root/.hacknet-backup-flag; \
    chmod 0777 /var/tmp/django_cache; \
    install -d -o mysql -g mysql -m 0755 /var/lib/mysql /run/mysqld; \
    install -d -o root -g root -m 0755 /run/sshd; \
    chmod 0700 /usr/local/bin/hacknet-entrypoint /usr/local/bin/hacknet-setup-archives; \
    chmod 0755 /usr/local/bin/hacknet-healthcheck; \
    printf '*/5 * * * * root find /var/tmp/django_cache -maxdepth 1 -type f -name "*.djcache*" -mmin +5 -delete\n' > /etc/cron.d/hacknet-cache-cleanup; \
    chmod 0644 /etc/cron.d/hacknet-cache-cleanup; \
    rm -f /etc/nginx/sites-enabled/*; \
    ln -s /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default; \
    ssh-keygen -A; \
    /usr/sbin/sshd -t; \
    rm -f /etc/ssh/ssh_host_*; \
    /opt/venv/bin/python /var/www/HackNet/manage.py collectstatic --noinput; \
    nginx -t; \
    /opt/venv/bin/python /var/www/HackNet/manage.py check

WORKDIR /var/www/HackNet
EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=8s --start-period=90s --retries=4 CMD ["/usr/local/bin/hacknet-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "-g", "--", "/usr/local/bin/hacknet-entrypoint"]
