# Independently authored HTB Era-inspired lab. All services are real Debian packages.
FROM debian:12-slim AS elf-builder
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends gcc binutils openssl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY native/monitor.c /src/monitor.c
RUN set -eux; mkdir /out; \
    gcc -O2 -o /out/monitor /src/monitor.c; \
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
      -subj "/O=Era Inc./CN=ELF verification" -keyout /out/key.pem -out /out/cert.pem; \
    objcopy --dump-section .text=/out/monitor-text.bin /out/monitor; \
    openssl cms -sign -binary -in /out/monitor-text.bin -signer /out/cert.pem \
      -inkey /out/key.pem -outform DER -out /out/text_sig.der -nodetach; \
    objcopy --add-section .text_sig=/out/text_sig.der /out/monitor; \
    objcopy --dump-section .text_sig=/out/roundtrip.der /out/monitor; \
    cmp /out/roundtrip.der /out/text_sig.der

FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      nginx php8.2-fpm php8.2-cli php8.2-sqlite3 php-ssh2 \
      vsftpd openssh-server cron openssl binutils zip unzip \
      curl ca-certificates procps \
 && groupadd devs \
 && useradd -m -s /bin/bash -G devs eric \
 && useradd -m -s /bin/sh yuri \
 && echo 'eric:america' | chpasswd \
 && echo 'yuri:mustang' | chpasswd \
 && mkdir -p /run/sshd /run/php /var/www/landing /var/www/file/files \
      /opt/era/flags /opt/era/private /var/lib/era \
      /srv/era-ftp/eric/ops /opt/AV/periodic-checks \
 && rm -rf /var/lib/apt/lists/*
COPY nginx.conf /etc/nginx/sites-available/default
COPY vsftpd.conf /etc/vsftpd.conf
COPY site/app.php /var/www/file/app.php
COPY site/landing.html /var/www/landing/index.html
COPY scripts/seed.php /opt/era/seed.php
COPY scripts/monitor.sh /usr/local/sbin/era-monitor
COPY scripts/entrypoint.sh /usr/local/sbin/era-entrypoint
COPY flags/archive.txt flags/identity.txt flags/ftp.txt flags/user.txt flags/root.txt /opt/era/flags/
COPY --from=elf-builder /out/monitor /opt/AV/periodic-checks/monitor
COPY --from=elf-builder /out/key.pem /opt/era/private/key.pem
COPY --from=elf-builder /out/cert.pem /opt/era/private/cert.pem
RUN set -eux; \
    chmod 0755 /usr/local/sbin/era-entrypoint /usr/local/sbin/era-monitor; \
    php -m | grep -qi 'sqlite3'; php -m | grep -qi 'ssh2'; \
    php /opt/era/seed.php; \
    chown -R www-data:www-data /var/www/file/files /var/lib/era; \
    chown www-data:www-data /opt/era/private/identity.txt; \
    chmod 0640 /opt/era/private/identity.txt; \
    chown -R root:eric /srv/era-ftp/eric; chmod 0750 /srv/era-ftp/eric; \
    chmod 0750 /srv/era-ftp/eric/ops; \
    chown eric:eric /srv/era-ftp/eric/ops/transfer.txt; chmod 0400 /srv/era-ftp/eric/ops/transfer.txt; \
    cp /opt/era/flags/user.txt /home/eric/user.txt; \
    cp /opt/era/flags/root.txt /root/root.txt; \
    chown eric:eric /home/eric/user.txt; chmod 0400 /home/eric/user.txt; \
    chmod 0600 /root/root.txt; \
    chown root:devs /opt/AV/periodic-checks /opt/AV/periodic-checks/monitor; \
    chmod 0770 /opt/AV/periodic-checks; chmod 0770 /opt/AV/periodic-checks/monitor; \
    printf '* * * * * root /usr/local/sbin/era-monitor\n' > /etc/cron.d/era-monitor; \
    chmod 0644 /etc/cron.d/era-monitor; \
    nginx -t; php -l /var/www/file/app.php; php -l /opt/era/seed.php; \
    for name in archive identity ftp user root; do test -s "/opt/era/flags/$name.txt"; done
EXPOSE 21 22 80
HEALTHCHECK --interval=25s --timeout=7s --start-period=35s --retries=3 \
  CMD curl -fsS -H 'Host: era.test' http://127.0.0.1/ >/dev/null \
  && curl -fsS -H 'Host: file.era.test' http://127.0.0.1/login.php >/dev/null \
  && bash -c 'echo > /dev/tcp/127.0.0.1/21 && echo > /dev/tcp/127.0.0.1/22'
ENTRYPOINT ["/usr/local/sbin/era-entrypoint"]
