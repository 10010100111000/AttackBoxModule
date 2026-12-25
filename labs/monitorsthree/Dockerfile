# MonitorsThree: authentic Cacti 1.2.26 and Mono-based Duplicati 2.0.8.1.
# Build only on an isolated runner. Do not publish before player-path acceptance.
FROM ubuntu:22.04 AS upstream
ARG CACTI_REF=release/1.2.26
ARG CACTI_COMMIT=73d9a60e24d6d826e6343b94d833b48c28b68643
ARG DUPLICATI_VERSION=2.0.8.1_beta_2024-05-07
ARG DUPLICATI_SHA256=516d83a78123f876a85e012d8adfccb31e77cdaf9bf85d527ce30b5541094675
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git unzip \
 && git clone --depth 1 --branch "$CACTI_REF" https://github.com/Cacti/cacti.git /tmp/cacti \
 && test "$(git -C /tmp/cacti rev-parse HEAD)" = "$CACTI_COMMIT" \
 && rm -rf /tmp/cacti/.git \
 && mkdir -p /opt/duplicati \
 && curl -fsSL "https://updates.duplicati.com/beta/duplicati-$DUPLICATI_VERSION.zip" -o /tmp/duplicati.zip \
 && echo "$DUPLICATI_SHA256  /tmp/duplicati.zip" | sha256sum -c - \
 && unzip -q /tmp/duplicati.zip -d /opt/duplicati \
 && test -f /opt/duplicati/Duplicati.Server.exe \
 && rm /tmp/duplicati.zip && rm -rf /var/lib/apt/lists/*

FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN printf '%s\n' \
 'deb http://archive.ubuntu.com/ubuntu jammy universe' \
 'deb http://archive.ubuntu.com/ubuntu jammy-updates universe' \
 'deb http://security.ubuntu.com/ubuntu jammy-security universe' \
 > /etc/apt/sources.list.d/monitorsthree-universe.list \
 && apt-get update && apt-get install -y --no-install-recommends \
 ca-certificates curl tini supervisor cron sqlite3 jq iproute2 procps net-tools tzdata \
 nginx mariadb-server mariadb-client openssh-server \
 php8.1-cli php8.1-fpm php8.1-mysql php8.1-gd php8.1-xml php8.1-mbstring \
 php8.1-curl php8.1-zip php8.1-intl php8.1-snmp php8.1-ldap php8.1-bcmath php8.1-gmp \
 rrdtool snmp mono-runtime libmono-system-data4.0-cil libmono-system-web4.0-cil \
 libmono-system-drawing4.0-cil libmono-system-net-http4.0-cil libmono-system-io-compression4.0-cil \
 libmono-system-runtime-serialization4.0-cil libmono-system-xml-linq4.0-cil libmono-system-transactions4.0-cil \
 libmono-system-serviceprocess4.0-cil libmono-system-web-services4.0-cil mono-xsp4 monodoc-http \
 && rm -rf /var/lib/apt/lists/*
COPY --from=upstream /tmp/cacti /var/www/html/cacti
COPY --from=upstream /opt/duplicati /usr/lib/duplicati
COPY artifacts/docker-compose.yml /opt/docker-compose.yml
COPY artifacts/containerd-info.txt /opt/containerd/README.txt
COPY artifacts/cacti-backup-note.txt /opt/backups/cacti/README.txt
COPY app/ /var/www/html/app/
COPY config/nginx.conf /etc/nginx/sites-available/monitorsthree
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/monitorsthree.cnf /etc/mysql/mariadb.conf.d/99-monitorsthree.cnf
COPY sql/ /opt/monitorsthree/sql/
COPY tests/duplicati-auth-smoke.php /opt/monitorsthree/tests/duplicati-auth-smoke.php
COPY scripts/ /usr/local/sbin/
COPY flags/1.0.0.json /etc/monitorsthree/flags.json
RUN set -eu; \
 useradd -m -s /bin/bash marcus; echo 'marcus:12345678910' | chpasswd; \
 mkdir -p /run/sshd /run/php /run/mysqld /var/log/supervisor /var/lib/php/sessions \
          /var/www/html/cacti/log /var/www/html/cacti/rra /var/www/html/cacti/cache \
          /var/www/html/cacti/resource; \
 chmod 1733 /var/lib/php/sessions; \
 if [ ! -d /var/lib/mysql/mysql ]; then mariadb-install-db --user=mysql --datadir=/var/lib/mysql; fi; \
 chown -R mysql:mysql /var/lib/mysql; \
 cp /var/www/html/cacti/include/config.php.dist /var/www/html/cacti/include/config.php; \
 chown root:www-data /var/www/html/cacti/include/config.php; chmod 0640 /var/www/html/cacti/include/config.php; \
 chown -R www-data:www-data /var/www/html/cacti/log /var/www/html/cacti/rra /var/www/html/cacti/cache /var/www/html/cacti/resource; \
 chmod 0775 /var/www/html/cacti/resource; \
 chown -R root:root /var/www/html/app; \
 chown root:www-data /var/www/html/app/admin/db.php; chmod 0640 /var/www/html/app/admin/db.php; \
 rm -f /etc/nginx/sites-enabled/default; \
 ln -s /etc/nginx/sites-available/monitorsthree /etc/nginx/sites-enabled/monitorsthree; \
 chmod 0700 /etc/monitorsthree; chmod 0600 /etc/monitorsthree/flags.json; \
 chmod 0755 /usr/local/sbin/monitorsthree-*; \
 chmod 0700 /usr/local/sbin/monitorsthree-duplicati /usr/local/sbin/monitorsthree-duplicati-seed.php; \
 chmod 0600 /opt/monitorsthree/sql/*.sql /opt/monitorsthree/tests/duplicati-auth-smoke.php; \
 mkdir -p /opt/duplicati/config /opt/backups/cacti; \
 chmod 0755 /opt/duplicati/config /opt/backups /opt/backups/cacti; \
 mkdir -p /source /source/home /source/etc; \
 mv /root /source/root; ln -s /source/root /root; \
 mv /home/marcus /source/home/marcus; ln -s /source/home/marcus /home/marcus; \
 mv /opt /source/opt; ln -s /source/opt /opt; \
 mv /etc/cron.d /source/etc/cron.d; ln -s /source/etc/cron.d /etc/cron.d; \
 mv /var /source/var; ln -s /source/var /var; \
 mv /tmp /source/tmp; ln -s /source/tmp /tmp; \
 chmod 0755 /source /source/home /source/opt /source/etc; \
 chmod 1777 /source/tmp
EXPOSE 22 80
HEALTHCHECK --interval=25s --timeout=12s --start-period=180s --retries=4 CMD ["/usr/local/sbin/monitorsthree-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/usr/local/sbin/monitorsthree-entrypoint"]
