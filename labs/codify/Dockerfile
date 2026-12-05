FROM node:18.20.8-bookworm-slim AS node-deps
WORKDIR /build
COPY app/package.json ./
RUN npm install --omit=dev --no-audit --no-fund --package-lock=false

FROM debian:12-slim AS mariadb-tools
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends mariadb-client \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive TZ=UTC NODE_ENV=production

RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && chmod 0755 /usr/sbin/policy-rc.d \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 bash ca-certificates libatomic1 libgcc-s1 libstdc++6 \
      libmariadb3 libreadline8 libncurses6 libncursesw6 mariadb-server-core openssh-server passwd sqlite3 sudo tini \
 && rm -f /usr/sbin/policy-rc.d \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=node-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=node-deps /build/node_modules /var/www/editor/node_modules
COPY --from=mariadb-tools /usr/bin/mariadb /usr/bin/mariadb
COPY --from=mariadb-tools /usr/bin/my_print_defaults /usr/bin/my_print_defaults
COPY --from=mariadb-tools /usr/bin/mariadb-dump /usr/bin/mariadb-dump
COPY app/index.js /var/www/editor/index.js
COPY app/views/ /var/www/editor/views/
COPY app/public/ /var/www/editor/public/
COPY contact/ /var/www/contact/
COPY config/apache-codify.conf /etc/apache2/sites-available/000-default.conf
COPY config/sshd_config /etc/ssh/sshd_config.d/99-codify.conf
COPY config/50-mariadb.cnf /etc/mysql/mariadb.conf.d/50-codify.cnf
COPY config/sudoers-joshua /etc/sudoers.d/joshua-codify
COPY scripts/entrypoint.sh /usr/local/bin/codify-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/codify-healthcheck
COPY scripts/mysql-backup.sh /opt/scripts/mysql-backup.sh
COPY flags/user.txt /home/joshua/user.txt
COPY flags/root.txt /root/root.txt
COPY credentials/releases/1.0.0.json /opt/codify/credentials.json

RUN set -eux; \
    groupadd --system mysql; \
    useradd --system --gid mysql --home-dir /nonexistent --shell /usr/sbin/nologin mysql; \
    groupadd --system sys-adm; \
    useradd --uid 1000 --create-home --shell /bin/bash svc; \
    useradd --uid 1001 --create-home --shell /bin/bash joshua; \
    passwd -l svc; \
    mkdir -p /run/sshd /run/mysqld /var/log/codify /var/backups/mysql /opt/codify; \
    chown mysql:mysql /run/mysqld; \
    ln -sf /dev/null /home/svc/.bash_history; \
    ln -sf /usr/bin/mariadb /usr/bin/mysql; \
    ln -sf /usr/bin/mariadb-dump /usr/bin/mysqldump; \
    chown -R root:svc /var/www/editor /var/www/contact; \
    find /var/www/editor /var/www/contact -type d -exec chmod 0750 {} \;; \
    find /var/www/editor /var/www/contact -type f -exec chmod 0640 {} \;; \
    sqlite3 /var/www/contact/tickets.db < /var/www/contact/schema.sql; \
    chown root:svc /var/www/contact/tickets.db; \
    chmod 0640 /var/www/contact/tickets.db; \
    chown joshua:joshua /home/joshua; \
    chmod 0750 /home/joshua; \
    chown joshua:joshua /home/joshua/user.txt; \
    chmod 0600 /home/joshua/user.txt; \
    chown root:root /root/root.txt /opt/codify/credentials.json; \
    chmod 0600 /root/root.txt /opt/codify/credentials.json; \
    chown root:root /opt/scripts/mysql-backup.sh /usr/local/bin/codify-entrypoint /usr/local/bin/codify-healthcheck; \
    chmod 0755 /opt/scripts/mysql-backup.sh /usr/local/bin/codify-entrypoint /usr/local/bin/codify-healthcheck; \
    chmod 0440 /etc/sudoers.d/joshua-codify; \
    a2enmod proxy proxy_http headers; \
    apachectl -t; \
    ssh-keygen -A; \
    sshd -t; \
    rm -f /etc/ssh/ssh_host_*; \
    visudo -cf /etc/sudoers; \
    bash -n /usr/local/bin/codify-entrypoint; \
    bash -n /usr/local/bin/codify-healthcheck; \
    bash -n /opt/scripts/mysql-backup.sh; \
    node --version | grep -F 'v18.20.8'; \
    node --check /var/www/editor/index.js; \
    (cd /var/www/editor && node -e 'const e=require("express/package.json"); const v=require("vm2/package.json"); if(e.version!=="4.18.2" || v.version!=="3.9.16") process.exit(1); console.log("Express="+e.version+" vm2="+v.version);'); \
    sqlite3 /var/www/contact/tickets.db 'SELECT username FROM users WHERE id=3' | grep -Fx joshua; \
    sqlite3 /var/www/contact/tickets.db 'SELECT COUNT(*) FROM tickets' | grep -Fx 2; \
    ldd /usr/bin/mariadb | tee /tmp/mariadb-client.ldd; \
    ldd /usr/bin/my_print_defaults | tee /tmp/mariadb-defaults.ldd; \
    ldd /usr/bin/mariadb-dump | tee /tmp/mariadb-dump.ldd; \
    if grep -q 'not found' /tmp/mariadb-client.ldd /tmp/mariadb-defaults.ldd /tmp/mariadb-dump.ldd; then exit 1; fi; \
    if ldd /usr/local/bin/node | grep -q 'not found'; then exit 1; fi; \
    rm -f /tmp/mariadb-client.ldd /tmp/mariadb-defaults.ldd /tmp/mariadb-dump.ldd; \
    rm -rf /usr/share/doc/* /usr/share/man/* /usr/share/info/* /usr/share/locale/* /usr/share/lintian/*; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

WORKDIR /var/www/editor
EXPOSE 22 80 3000
HEALTHCHECK --interval=15s --timeout=6s --start-period=60s --retries=8 CMD ["/usr/local/bin/codify-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/codify-entrypoint"]
