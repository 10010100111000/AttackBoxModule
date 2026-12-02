# HTB Era-inspired challenge; native OS packages and independently authored application.
FROM debian:12-slim AS signature-builder
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential binutils openssl ca-certificates && rm -rf /var/lib/apt/lists/*
COPY native/monitor.c /src/monitor.c
RUN set -eux; mkdir -p /out; \
    gcc -O2 -Wall -o /out/monitor /src/monitor.c; \
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
      -subj "/O=Era Inc./CN=ELF verification/emailAddress=yurivich@era.com" -keyout /out/key.pem -out /out/cert.pem; \
    objcopy --dump-section .text=/out/text.bin /out/monitor; \
    openssl cms -sign -binary -in /out/text.bin -signer /out/cert.pem \
      -inkey /out/key.pem -outform DER -out /out/text_sig.der -nodetach; \
    objcopy --add-section .text_sig=/out/text_sig.der /out/monitor; \
    objcopy --dump-section .text_sig=/out/check.der /out/monitor; \
    cmp /out/text_sig.der /out/check.der

FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      nginx php8.2-fpm php8.2-cli php8.2-sqlite3 php8.2-zip php-ssh2 \
      vsftpd openssh-server cron openssl binutils zip unzip \
      curl ca-certificates procps file \
 && rm -rf /var/lib/apt/lists/*
RUN set -eux; \
    groupadd devs; \
    useradd --create-home --shell /bin/bash --groups devs eric; \
    useradd --create-home --shell /bin/sh yuri; \
    echo 'eric:america' | chpasswd; \
    echo 'yuri:mustang' | chpasswd; \
    mkdir -p /run/sshd /run/php /var/www/landing /var/www/file/files \
      /opt/era/flags /opt/era/private /var/lib/era \
      /srv/era-ftp/yuri/deployment /srv/era-ftp/yuri/php8.2_conf \
      /opt/AV/periodic-checks /var/run/vsftpd/empty
COPY nginx.conf /etc/nginx/sites-available/default
COPY vsftpd.conf /etc/vsftpd.conf
COPY config/ftp-denied-users /etc/vsftpd.user_list
COPY config/sshd-era.conf /etc/ssh/sshd_config.d/era.conf
COPY site/landing.html /var/www/landing/index.html
COPY site/ /var/www/file/
COPY scripts/seed.php /usr/local/lib/era/seed.php
COPY scripts/entrypoint.sh /usr/local/sbin/era-entrypoint
COPY scripts/monitor.sh /root/initiate_monitoring.sh
COPY flags/archive.txt flags/identity.txt flags/ftp.txt flags/user.txt flags/root.txt /opt/era/flags/
COPY --from=signature-builder /out/monitor /opt/AV/periodic-checks/monitor
COPY --from=signature-builder /out/key.pem /opt/era/private/key.pem
COPY --from=signature-builder /out/cert.pem /opt/era/private/cert.pem
RUN set -eux; \
    chmod 0755 /usr/local/sbin/era-entrypoint; chmod 0700 /root/initiate_monitoring.sh; \
    php -m | grep -qi 'sqlite3'; php -m | grep -qi 'zip'; php -m | grep -qi 'ssh2'; \
    for p in /var/www/file/*.php; do php -l "$p"; done; \
    php /usr/local/lib/era/seed.php; \
    cp /opt/era/flags/user.txt /home/eric/user.txt; \
    cp /opt/era/flags/root.txt /root/root.txt; \
    cp /etc/php/8.2/mods-available/ssh2.ini /srv/era-ftp/yuri/php8.2_conf/ssh2.ini; \
    ssh2_module="$(php -r 'echo (new ReflectionExtension("ssh2"))->getFileName();')"; \
    test -f "$ssh2_module"; \
    cp "$ssh2_module" /srv/era-ftp/yuri/php8.2_conf/ssh2.so; \
    chown -R www-data:www-data /var/www/file/files /var/lib/era; \
    chmod 0750 /var/lib/era; \
    chmod 0640 /var/lib/era/filedb.sqlite /opt/era/template.sqlite; \
    chown www-data:www-data /var/lib/era/filedb.sqlite; \
    chown root:www-data /opt/era/private/identity.txt; \
    chmod 0640 /opt/era/private/identity.txt; \
    chmod 0700 /opt/era/flags; \
    chmod 0600 /opt/era/private/key.pem; \
    chown root:eric /home/eric/user.txt; chmod 0640 /home/eric/user.txt; \
    chmod 0600 /root/root.txt; \
    chown -R root:root /srv/era-ftp/yuri; \
    chmod 0755 /srv/era-ftp/yuri /srv/era-ftp/yuri/deployment /srv/era-ftp/yuri/php8.2_conf; \
    chmod 0644 /srv/era-ftp/yuri/deployment/transfer-audit.txt; \
    chown root:devs /opt/AV/periodic-checks /opt/AV/periodic-checks/monitor; \
    chmod 0770 /opt/AV/periodic-checks; chmod 0760 /opt/AV/periodic-checks/monitor; \
    touch /opt/AV/periodic-checks/status.log; \
    chown root:devs /opt/AV/periodic-checks/status.log; \
    chmod 0660 /opt/AV/periodic-checks/status.log; \
    printf '* * * * * root /root/initiate_monitoring.sh\n' > /etc/cron.d/era-monitor; \
    chmod 0644 /etc/cron.d/era-monitor; \
    nginx -t; \
    for name in archive identity ftp user root; do test -s "/opt/era/flags/$name.txt"; done; \
    test -s /var/www/file/files/site-backup-30-08-24.zip; \
    test -s /var/www/file/files/signing.zip; \
    test -s /opt/era/template.sqlite
EXPOSE 21 80 30000-30010
HEALTHCHECK --interval=25s --timeout=7s --start-period=35s --retries=3 \
  CMD curl -fsS -H 'Host: era.test' http://127.0.0.1/ >/dev/null \
  && curl -fsS -H 'Host: file.era.test' http://127.0.0.1/login.php >/dev/null \
  && bash -c 'echo > /dev/tcp/127.0.0.1/21 && echo > /dev/tcp/127.0.0.1/22'
ENTRYPOINT ["/usr/local/sbin/era-entrypoint"]
