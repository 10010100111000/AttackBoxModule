FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends nginx php8.2-fpm php8.2-cli php8.2-sqlite3 php-ssh2 vsftpd openssh-server cron openssl binutils zip unzip curl ca-certificates procps && rm -rf /var/lib/apt/lists/*
COPY nginx.conf /etc/nginx/sites-available/default
COPY vsftpd.conf /etc/vsftpd.conf
COPY site/ /var/www/file/
COPY scripts/ /usr/local/lib/era/
COPY native/ /usr/local/src/era/
COPY scripts/entrypoint.sh /usr/local/sbin/era-entrypoint
RUN useradd -m -s /bin/bash eric && echo 'eric:america' | chpasswd && mkdir -p /srv/era-ftp/eric /opt/era/flags && chmod 0755 /usr/local/sbin/era-entrypoint && nginx -t && php -l /var/www/file/app.php
EXPOSE 21 22 80
HEALTHCHECK --interval=25s --timeout=7s --start-period=30s --retries=3 CMD curl -fsS -H 'Host: file.era.test' http://127.0.0.1/ >/dev/null && bash -c 'echo > /dev/tcp/127.0.0.1/21 && echo > /dev/tcp/127.0.0.1/22'
ENTRYPOINT ["/usr/local/sbin/era-entrypoint"]
