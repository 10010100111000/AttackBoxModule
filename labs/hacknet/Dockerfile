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
ARG ROOT_LOGIN_PASSWORD="h4ck3rs4re3veRywh3re99"
ARG GPG_KEY_PASSPHRASE="sweetheart"
ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_ROOT_PASSWORD="LocalDbRoot-Only-2026!"

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 libmariadb3 mariadb-server-core mariadb-client nginx openssh-server \
      cron gnupg ca-certificates curl procps tini \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /var/lib/mysql/* /usr/share/doc/* /usr/share/man/* /usr/share/info/* /usr/share/locale/*

COPY --from=python-builder /opt/venv /opt/venv
COPY requirements.txt manage.py /var/www/HackNet/
COPY HackNet/ /var/www/HackNet/HackNet/
COPY SocialNetwork/ /var/www/HackNet/SocialNetwork/
COPY archive/ /var/www/HackNet/archive/
COPY config/seed.json /root/hacknet-seed.json
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/mariadb.cnf /etc/mysql/mariadb.conf.d/60-hacknet.cnf
COPY scripts/entrypoint.sh /usr/local/bin/hacknet-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/hacknet-healthcheck
COPY scripts/setup-archives.sh /usr/local/bin/hacknet-setup-archives
COPY flags/user.txt /home/mikey/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    getent group mysql >/dev/null 2>&1 || groupadd --system mysql; \
    getent passwd mysql >/dev/null 2>&1 || useradd --system --gid mysql --home-dir /nonexistent --shell /usr/sbin/nologin mysql; \
    useradd --uid 1000 --create-home --shell /bin/bash mikey; \
    useradd --uid 1001 --create-home --gid www-data --groups www-data --shell /bin/bash sandy; \
    echo 'mikey:mYd4rks1dEisH3re' | chpasswd; \
    echo "root:${ROOT_LOGIN_PASSWORD}" | chpasswd; \
    passwd -l sandy; \
    install -d -o root -g mikey -m 0750 /home/mikey; \
    chown root:mikey /home/mikey/user.txt; chmod 0640 /home/mikey/user.txt; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    install -d -o sandy -g www-data -m 0750 /home/sandy/.ssh; \
    install -d -o sandy -g www-data -m 0777 /var/tmp/django_cache; \
    install -d -o sandy -g www-data -m 0775 /var/www/HackNet/media /var/www/HackNet/backups; \
    chown -R root:www-data /var/www/HackNet; \
    find /var/www/HackNet -type d -exec chmod 0755 {} +; \
    find /var/www/HackNet -type f -exec chmod 0644 {} +; \
    chown -R sandy:www-data /var/www/HackNet/media /var/www/HackNet/backups; \
    chmod 0700 /var/www/HackNet/archive; \
    chmod 0600 /var/www/HackNet/archive/*.sql; \
    chown root:root /root/hacknet-seed.json; chmod 0600 /root/hacknet-seed.json; \
    printf '%s\n' "GPG_KEY_PASSPHRASE=$GPG_KEY_PASSPHRASE" > /root/.hacknet-secrets; \
    chmod 0600 /root/.hacknet-secrets; \
    chmod 0777 /var/tmp/django_cache; \
    rm -rf /var/lib/mysql/*; \
    install -d -o mysql -g mysql -m 0755 /var/lib/mysql /run/mysqld; \
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal; \
    install -d -o root -g root -m 0755 /run/sshd; \
    chmod 0755 /usr/local/bin/hacknet-entrypoint /usr/local/bin/hacknet-healthcheck /usr/local/bin/hacknet-setup-archives; \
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
