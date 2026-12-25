# MonitorsThree: authentic Cacti 1.2.26 and Mono-based Duplicati 2.0.8.1.
# Build only on an isolated runner. Do not publish before player-path acceptance.
FROM ubuntu:22.04 AS upstream
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
ARG CACTI_REF=release/1.2.26
ARG CACTI_COMMIT=73d9a60e24d6d826e6343b94d833b48c28b68643
ARG DUPLICATI_VERSION=2.0.8.1_beta_2024-05-07
ARG DUPLICATI_SHA256=516d83a78123f876a85e012d8adfccb31e77cdaf9bf85d527ce30b5541094675
ARG MONITORSTHREE_EXPORT_COMMIT=9465e4c55a290db44bdc34a66d6fefe08847a59a
ARG MONITORSTHREE_EXPORT_BLOB=13f8a24d2ec29d96b2a21b46a5943519521b5d14
ARG XSP_COMMIT=3330ff0790eaa48b0b54174edc0736b9b6006841
RUN printf '%s\n' \
 'deb http://archive.ubuntu.com/ubuntu jammy universe' \
 'deb http://archive.ubuntu.com/ubuntu jammy-updates universe' \
 'deb http://security.ubuntu.com/ubuntu jammy-security universe' \
 > /etc/apt/sources.list.d/monitorsthree-universe.list \
 && apt-get update && apt-get install -y --no-install-recommends \
 ca-certificates curl git unzip zip autoconf automake build-essential libtool libtool-bin pkg-config mono-devel \
 && git clone --depth 1 --branch "$CACTI_REF" https://github.com/Cacti/cacti.git /tmp/cacti \
 && test "$(git -C /tmp/cacti rev-parse HEAD)" = "$CACTI_COMMIT" \
 && git init /tmp/xsp \
 && git -C /tmp/xsp remote add origin https://github.com/mono/xsp.git \
 && git -C /tmp/xsp fetch --depth 1 origin "$XSP_COMMIT" \
 && git -C /tmp/xsp checkout --detach FETCH_HEAD \
 && test "$(git -C /tmp/xsp rev-parse HEAD)" = "$XSP_COMMIT" \
 && cd /tmp/xsp \
 && NOCONFIGURE=1 ./autogen.sh \
 && ./configure --prefix=/usr --disable-maintainer-mode --disable-docs \
 && make -C src/Mono.WebServer 4.0/Mono.WebServer2.dll \
 && make -C src/Mono.WebServer.XSP xsp4.exe \
 && mkdir -p /tmp/xsp-install/usr/bin \
 && gacutil -package 4.5 -root /tmp/xsp-install/usr/lib -i /tmp/xsp/src/Mono.WebServer/4.0/Mono.WebServer2.dll \
 && gacutil -package 4.5 -root /tmp/xsp-install/usr/lib -i /tmp/xsp/src/Mono.WebServer.XSP/xsp4.exe \
 && sed -e 's,@plat_bindir@,/usr/lib/mono/4.5,g' \
        -e 's,@exe_file@,xsp4.exe,g' \
        -e 's,@RUNTIME@,mono,g' \
        /tmp/xsp/scripts/script.in > /tmp/xsp-install/usr/bin/xsp4 \
 && chmod 0755 /tmp/xsp-install/usr/bin/xsp4 \
 && test -e /tmp/xsp-install/usr/lib/mono/4.5/xsp4.exe \
 && test -e /tmp/xsp-install/usr/lib/mono/4.5/Mono.WebServer2.dll \
 && cd / \
 && rm -rf /tmp/xsp/.git /tmp/cacti/.git \
 && mkdir -p /opt/duplicati /tmp/monitorsthree-export /tmp/monitorsthree-backups \
 && curl --retry 3 --retry-delay 2 -fsSL "https://updates.duplicati.com/beta/duplicati-$DUPLICATI_VERSION.zip" -o /tmp/duplicati.zip \
 && echo "$DUPLICATI_SHA256  /tmp/duplicati.zip" | sha256sum -c - \
 && unzip -q /tmp/duplicati.zip -d /opt/duplicati \
 && test -f /opt/duplicati/Duplicati.Server.exe \
 && curl --retry 3 --retry-delay 2 -fsSL "https://raw.githubusercontent.com/Gianlush/Workspace_Ethical_Hacking/$MONITORSTHREE_EXPORT_COMMIT/hack_the_box/htb_machines/monitors_three/export/monitorsthree.htb%3A6666.zip" -o /tmp/monitorsthree-export.zip \
 && test "$(git hash-object /tmp/monitorsthree-export.zip)" = "$MONITORSTHREE_EXPORT_BLOB" \
 && unzip -q /tmp/monitorsthree-export.zip -d /tmp/monitorsthree-export \
 && cp "/tmp/monitorsthree-export/monitorsthree.htb:6666/Duplicati-server.sqlite" /tmp/Duplicati-server.sqlite \
 && cp "/tmp/monitorsthree-export/monitorsthree.htb:6666/CTADPNHLTC.sqlite" /tmp/CTADPNHLTC.sqlite \
 && test "$(stat -c %s /tmp/Duplicati-server.sqlite)" = 90112 \
 && test "$(stat -c %s /tmp/CTADPNHLTC.sqlite)" = 2461696 \
 && for volume in /tmp/monitorsthree-export/monitorsthree.htb:6666/opt/duplicati-*.dlist /tmp/monitorsthree-export/monitorsthree.htb:6666/opt/duplicati-*.dblock /tmp/monitorsthree-export/monitorsthree.htb:6666/opt/duplicati-*.dindex; do \
      [ -d "$volume" ] || continue; \
      name=$(basename "$volume"); \
      (cd "$volume" && find . -mindepth 1 -print0 | xargs -0 zip -q "/tmp/monitorsthree-backups/$name.zip"); \
    done \
 && test "$(find /tmp/monitorsthree-backups -maxdepth 1 -type f -name '*.dlist.zip' | wc -l | tr -d ' ')" = 3 \
 && test "$(find /tmp/monitorsthree-backups -maxdepth 1 -type f -name '*.dblock.zip' | wc -l | tr -d ' ')" = 3 \
 && test "$(find /tmp/monitorsthree-backups -maxdepth 1 -type f -name '*.dindex.zip' | wc -l | tr -d ' ')" = 3 \
 && for archive in /tmp/monitorsthree-backups/*.zip; do unzip -tq "$archive" >/dev/null; done \
 && rm -f /tmp/duplicati.zip /tmp/monitorsthree-export.zip \
 && rm -rf /tmp/monitorsthree-export \
 && rm -rf /var/lib/apt/lists/*
FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN printf '%s\n' \
 'deb http://archive.ubuntu.com/ubuntu jammy universe' \
 'deb http://archive.ubuntu.com/ubuntu jammy-updates universe' \
 'deb http://security.ubuntu.com/ubuntu jammy-security universe' \
 > /etc/apt/sources.list.d/monitorsthree-universe.list \
 && apt-get update && apt-get install -y --no-install-recommends \
 ca-certificates curl tini supervisor cron sqlite3 jq iproute2 procps net-tools tzdata \
 nginx mariadb-server mariadb-client openssh-server openssh-client \
 php8.1-cli php8.1-fpm php8.1-mysql php8.1-gd php8.1-xml php8.1-mbstring \
 php8.1-curl php8.1-zip php8.1-intl php8.1-snmp php8.1-ldap php8.1-bcmath php8.1-gmp \
 rrdtool snmp mono-runtime libmono-system-data4.0-cil libmono-system-web4.0-cil \
 libmono-system-drawing4.0-cil libmono-system-net-http4.0-cil libmono-system-io-compression4.0-cil \
 libmono-system-runtime-serialization4.0-cil libmono-system-xml-linq4.0-cil libmono-system-transactions4.0-cil \
 libmono-system-serviceprocess4.0-cil libmono-system-web-services4.0-cil mono-xsp4 monodoc-http \
 && rm -rf /var/lib/apt/lists/*
COPY --from=upstream /tmp/cacti /var/www/html/cacti
COPY --from=upstream /tmp/xsp-install/usr/bin/xsp4 /usr/bin/xsp4
COPY --from=upstream /tmp/xsp-install/usr/lib/mono/ /usr/lib/mono/
COPY --from=upstream /opt/duplicati /usr/lib/duplicati
COPY --from=upstream /tmp/Duplicati-server.sqlite /opt/duplicati/config/Duplicati-server.sqlite
COPY --from=upstream /tmp/CTADPNHLTC.sqlite /opt/duplicati/config/CTADPNHLTC.sqlite
COPY --from=upstream /tmp/monitorsthree-backups/ /opt/backups/cacti/
COPY artifacts/docker-compose.yml /opt/docker-compose.yml
COPY artifacts/containerd-info.txt /opt/containerd/README.txt
COPY app/ /var/www/html/app/
COPY config/nginx.conf /etc/nginx/sites-available/monitorsthree
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/monitorsthree.cnf /etc/mysql/mariadb.conf.d/99-monitorsthree.cnf
COPY sql/ /opt/monitorsthree/sql/
COPY tests/ /opt/monitorsthree/tests/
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
 chmod 0700 /usr/local/sbin/monitorsthree-duplicati; \
 chmod 0600 /opt/monitorsthree/sql/*.sql /opt/monitorsthree/tests/*; \
 mkdir -p /opt/duplicati/config /opt/backups/cacti; \
 chown root:marcus /opt/duplicati/config /opt/duplicati/config/*.sqlite; \
 chmod 0750 /opt/duplicati/config; chmod 0640 /opt/duplicati/config/*.sqlite; \
 chmod 0755 /opt/backups /opt/backups/cacti; chmod 0644 /opt/backups/cacti/*.zip; \
 mkdir -p /source /source/home /source/etc; \
 mv /root /source/root; ln -s /source/root /root; chmod 0700 /source/root; \
 mv /home/marcus /source/home/marcus; ln -s /source/home/marcus /home/marcus; \
 mv /opt /source/opt; ln -s /source/opt /opt; ln -s /opt/duplicati/config /config; \
 test -s /config/Duplicati-server.sqlite; test -s /config/CTADPNHLTC.sqlite; \
 mv /etc/cron.d /source/etc/cron.d; ln -s /source/etc/cron.d /etc/cron.d; \
 mv /var /source/var; ln -s /source/var /var; \
 mv /tmp /source/tmp; ln -s /source/tmp /tmp; \
 chmod 0755 /source /source/home /source/opt /source/etc; \
 chmod 1777 /source/tmp
EXPOSE 22 80
HEALTHCHECK --interval=25s --timeout=12s --start-period=180s --retries=4 CMD ["/usr/local/sbin/monitorsthree-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/usr/local/sbin/monitorsthree-entrypoint"]
