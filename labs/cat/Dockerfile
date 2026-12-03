FROM gitea/gitea:1.22.0@sha256:ff5addffde6abf6e57a7def08f45281eab2a86d2ff6cd92ac88ff84263a87547 AS gitea-binary
RUN apk add --no-cache xz && xz -9 /app/gitea/gitea

FROM debian:bullseye-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://archive.debian.org/debian bullseye main' \
      'deb [check-valid-until=no] http://archive.debian.org/debian-security bullseye-security main' \
      > /etc/apt/sources.list; \
    apt-get -o Acquire::Check-Valid-Until=false update; \
    apt-get install -y --no-install-recommends \
      apache2 php7.4 libapache2-mod-php7.4 php7.4-sqlite3 php7.4-gd php7.4-mbstring php7.4-xml \
      sqlite3 openssh-server git postfix mailutils supervisor curl ca-certificates \
      chromium chromium-driver python3 python3-selenium iproute2 procps musl xz-utils; \
    sed -i -E 's/^(smtp[[:space:]]+inet[[:space:]]+n[[:space:]]+-[[:space:]]+)y([[:space:]]+-[[:space:]]+-[[:space:]]+smtpd)$/\1n\2/' /etc/postfix/master.cf; \
    grep -Eq '^smtp[[:space:]]+inet[[:space:]]+n[[:space:]]+-[[:space:]]+n[[:space:]]+-[[:space:]]+-[[:space:]]+smtpd /run/sshd /var/www/cat.trytopwn.test/uploads /var/www/flags /databases \
      /etc/gitea /var/lib/gitea/custom/conf /var/lib/gitea/data /var/lib/gitea/log \
      /var/lib/gitea/repositories /var/mail /opt/cat
COPY --from=gitea-binary /app/gitea/gitea.xz /opt/gitea.xz
COPY --from=gitea-binary /lib/ld-musl-x86_64.so.1 /lib/ld-musl-x86_64.so.1
COPY --from=gitea-binary /lib/libc.musl-x86_64.so.1 /lib/libc.musl-x86_64.so.1
COPY site/ /var/www/cat.trytopwn.test/
COPY config/apache-cat.conf /etc/apache2/sites-available/000-default.conf
COPY config/php-cat.ini /etc/php/7.4/apache2/conf.d/99-cat.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/supervisord.conf /etc/supervisor/conf.d/cat.conf
COPY schema.sql /opt/cat/schema.sql
COPY flags/web.txt /opt/cat/flags/web.txt
COPY flags/user.txt /opt/cat/flags/user.txt
COPY flags/root.txt /opt/cat/flags/root.txt
COPY gitea-seed/ /opt/cat/gitea-seed/
COPY scripts/ /opt/cat/scripts/
RUN set -eu; \
    xz -t /opt/gitea.xz; \
    groupadd --gid 1000 axel; useradd --uid 1000 --gid axel --create-home --shell /bin/bash axel; \
    groupadd --gid 1001 rosa; useradd --uid 1001 --gid rosa --groups adm --create-home --shell /bin/bash rosa; \
    groupadd --gid 1003 reviewer; useradd --uid 1002 --create-home --groups mail,reviewer --shell /bin/bash jobert; \
    useradd --system --uid 114 --home-dir /home/git --create-home --shell /bin/bash git; \
    chown -R git:git /var/lib/gitea; \
    chown -R www-data:www-data /var/www/cat.trytopwn.test /databases; \
    chmod 0755 /var/www/cat.trytopwn.test; \
    chmod 0775 /var/www/cat.trytopwn.test/uploads; \
    a2enmod rewrite headers; \
    chmod 0600 /opt/cat/schema.sql; \
    chmod 0700 /opt/cat/scripts/entrypoint.sh /opt/cat/scripts/init-gitea.sh /opt/cat/scripts/seed-access-log.sh /opt/cat/scripts/healthcheck.sh; \
    chown root:reviewer /opt/cat/scripts/reviewer.py; chmod 0750 /opt/cat/scripts/reviewer.py; \
    rm -f /etc/ssh/ssh_host_*; \
    chown root:root /etc/ssh/sshd_config; chmod 0644 /etc/ssh/sshd_config
EXPOSE 22/tcp 80/tcp
HEALTHCHECK --interval=20s --timeout=8s --start-period=60s --retries=3 CMD ["/opt/cat/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/cat/scripts/entrypoint.sh"]
 /etc/postfix/master.cf; \
    rm -rf /var/lib/apt/lists/*; \
    mkdir -p /run/sshd /var/www/cat.trytopwn.test/uploads /var/www/flags /databases \
      /etc/gitea /var/lib/gitea/custom/conf /var/lib/gitea/data /var/lib/gitea/log \
      /var/lib/gitea/repositories /var/mail /opt/cat
COPY --from=gitea-binary /app/gitea/gitea.xz /opt/gitea.xz
COPY --from=gitea-binary /lib/ld-musl-x86_64.so.1 /lib/ld-musl-x86_64.so.1
COPY --from=gitea-binary /lib/libc.musl-x86_64.so.1 /lib/libc.musl-x86_64.so.1
COPY site/ /var/www/cat.trytopwn.test/
COPY config/apache-cat.conf /etc/apache2/sites-available/000-default.conf
COPY config/php-cat.ini /etc/php/7.4/apache2/conf.d/99-cat.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/supervisord.conf /etc/supervisor/conf.d/cat.conf
COPY schema.sql /opt/cat/schema.sql
COPY flags/web.txt /opt/cat/flags/web.txt
COPY flags/user.txt /opt/cat/flags/user.txt
COPY flags/root.txt /opt/cat/flags/root.txt
COPY gitea-seed/ /opt/cat/gitea-seed/
COPY scripts/ /opt/cat/scripts/
RUN set -eu; \
    xz -t /opt/gitea.xz; \
    groupadd --gid 1000 axel; useradd --uid 1000 --gid axel --create-home --shell /bin/bash axel; \
    groupadd --gid 1001 rosa; useradd --uid 1001 --gid rosa --groups adm --create-home --shell /bin/bash rosa; \
    groupadd --gid 1003 reviewer; useradd --uid 1002 --create-home --groups mail,reviewer --shell /bin/bash jobert; \
    useradd --system --uid 114 --home-dir /home/git --create-home --shell /bin/bash git; \
    chown -R git:git /var/lib/gitea; \
    chown -R www-data:www-data /var/www/cat.trytopwn.test /databases; \
    chmod 0755 /var/www/cat.trytopwn.test; \
    chmod 0775 /var/www/cat.trytopwn.test/uploads; \
    a2enmod rewrite headers; \
    chmod 0600 /opt/cat/schema.sql; \
    chmod 0700 /opt/cat/scripts/entrypoint.sh /opt/cat/scripts/init-gitea.sh /opt/cat/scripts/seed-access-log.sh /opt/cat/scripts/healthcheck.sh; \
    chown root:reviewer /opt/cat/scripts/reviewer.py; chmod 0750 /opt/cat/scripts/reviewer.py; \
    rm -f /etc/ssh/ssh_host_*; \
    chown root:root /etc/ssh/sshd_config; chmod 0644 /etc/ssh/sshd_config
EXPOSE 22/tcp 80/tcp
HEALTHCHECK --interval=20s --timeout=8s --start-period=60s --retries=3 CMD ["/opt/cat/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/cat/scripts/entrypoint.sh"]
