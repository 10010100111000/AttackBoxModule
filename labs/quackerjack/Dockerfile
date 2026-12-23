ARG CENTOS_IMAGE=centos:7.7.1908@sha256:8f2c78ca3141051eef77fb083066222abf20330a2345c970a5a61427aeb2dc7b
FROM ${CENTOS_IMAGE} AS rconfig-source

RUN rm -f /etc/yum.repos.d/*.repo
COPY config/CentOS-Vault.repo /etc/yum.repos.d/CentOS-Vault.repo
RUN yum clean all \
    && yum makecache fast \
    && yum install -y git ca-certificates \
    && yum clean all \
    && rm -rf /var/cache/yum

ARG RCONFIG_SOURCE_COMMIT=20f4e3d87e84663d922b937842fddd9af1b68dd9
RUN set -eux; \
    mkdir -p /opt/rconfig-source; \
    cd /opt/rconfig-source; \
    git init; \
    git remote add origin https://github.com/rconfig/rconfig-v3.git; \
    git fetch --depth 1 origin "${RCONFIG_SOURCE_COMMIT}"; \
    git checkout --detach FETCH_HEAD; \
    rm -rf .git; \
    grep -Fq '$config_version = "3.9.3";' www/install/config.inc.php.template; \
    sed -i 's/config_version = "3.9.3"/config_version = "3.9.4"/' www/install/config.inc.php.template; \
    grep -Fq '$config_version = "3.9.4";' www/install/config.inc.php.template; \
    grep -Fq 'exit();' www/includes/head.inc.php

FROM ${CENTOS_IMAGE}

LABEL org.opencontainers.image.title="Quackerjack" \
      org.opencontainers.image.description="CentOS 7 / rConfig 3.9.4 Proving Grounds reconstruction" \
      org.opencontainers.image.source="https://github.com/10010100111000/AttackBoxModule/tree/feat/lab-quackerjack/labs/quackerjack" \
      org.opencontainers.image.licenses="GPL-3.0"

RUN rm -f /etc/yum.repos.d/*.repo
COPY config/CentOS-Vault.repo /etc/yum.repos.d/CentOS-Vault.repo
COPY config/MariaDB.repo /etc/yum.repos.d/MariaDB.repo

RUN set -eux; \
    yum clean all; \
    yum makecache fast; \
    yum install -y \
      httpd mod_ssl \
      php php-cli php-common php-mysqlnd php-pdo php-gd php-ldap php-curl php-mbstring php-xml php-process \
      vsftpd openssh-server rpcbind samba cronie findutils sudo zip \
      MariaDB-server MariaDB-client \
      curl openssl procps-ng net-tools iproute rsync unzip tar gzip which python; \
    test "$(rpm -q --qf '%{VERSION}' httpd)" = "2.4.6"; \
    test "$(rpm -q --qf '%{VERSION}' php)" = "5.4.16"; \
    test "$(rpm -q --qf '%{VERSION}' vsftpd)" = "3.0.2"; \
    test "$(rpm -q --qf '%{VERSION}' openssh-server)" = "7.4p1"; \
    test "$(rpm -q --qf '%{VERSION}' rpcbind)" = "0.2.0"; \
    test "$(rpm -q --qf '%{VERSION}' samba)" = "4.10.4"; \
    test "$(rpm -q --qf '%{VERSION}' MariaDB-server)" = "10.3.23"; \
    test "$(rpm -q --qf '%{VERSION}' sudo)" = "1.8.23"; \
    test "$(rpm -q --qf '%{VERSION}' zip)" = "3.0"; \
    yum clean all; \
    rm -rf /var/cache/yum

COPY --from=rconfig-source /opt/rconfig-source /home/rconfig
COPY templates/ /home/rconfig/templates/
COPY config/httpd-rconfig-ssl.conf /etc/httpd/conf.d/rconfig-ssl.conf
COPY config/mariadb-server.cnf /etc/my.cnf.d/server.cnf
COPY config/php-rconfig.ini /etc/php.d/99-rconfig.ini
COPY config/vsftpd.conf /etc/vsftpd/vsftpd.conf
COPY config/smb.conf /etc/samba/smb.conf
COPY scripts/ /opt/quackerjack/scripts/
COPY seed.sql /opt/quackerjack/seed.sql
COPY flags/manifest.json /opt/quackerjack/flags/manifest.json
COPY flags/releases/1.0.0.json /opt/quackerjack/flags/releases/1.0.0.json

RUN set -eux; \
    mkdir -p /home/rconfig/config /home/rconfig/data /home/rconfig/templates /home/rconfig/reports /home/rconfig/logs/phpLog /home/rconfig/logs/wwwlogs \
             /home/rconfig/backups /home/rconfig/backups/syslogs /home/rconfig/tmp \
             /var/log/mariadb /var/log/samba /run/sshd /run/rpcbind /var/run/samba \
             /var/ftp/pub /var/lib/samba/printers /var/lib/php/session \
             /opt/quackerjack/flags/releases; \
    cp /home/rconfig/www/install/config.inc.php.template /home/rconfig/config/config.inc.php; \
    sed -i \
      -e 's/_DATABASEHOST/localhost/g' \
      -e 's/_DATABASEPORT/3306/g' \
      -e 's/_DATABASENAME/rconfig/g' \
      -e 's/_DATABASEUSERNAME/rconfig/g' \
      -e 's/_DATABASEPASSWORD/rConfig!2026/g' \
      /home/rconfig/config/config.inc.php; \
    grep -Fq '$config_version = "3.9.4";' /home/rconfig/config/config.inc.php; \
    cp /home/rconfig/www/install/rconfig.sql /opt/quackerjack/rconfig.sql; \
    rm -rf /home/rconfig/www/install; \
    rm -f /etc/httpd/conf.d/ssl.conf; \
    if [ -f /usr/share/httpd/noindex/index.html ]; then cp /usr/share/httpd/noindex/index.html /var/www/html/index.html; fi; \
    touch /home/rconfig/www/lib/ajaxHandlers/publicIp.txt; \
    chown -R apache:apache /home/rconfig; \
    chown root:root /var/ftp/pub; \
    chmod 0755 /var/ftp/pub; \
    chmod 0700 /opt/quackerjack/flags /opt/quackerjack/flags/releases; \
    chmod 0600 /opt/quackerjack/flags/manifest.json /opt/quackerjack/flags/releases/1.0.0.json; \
    chmod 0750 /opt/quackerjack/scripts/*.sh; \
    chmod 4755 /usr/bin/find; \
    for script in /opt/quackerjack/scripts/*.sh; do bash -n "$script"; done; \
    /opt/quackerjack/scripts/build_seed.sh

EXPOSE 21/tcp 22/tcp 80/tcp 111/tcp 111/udp 139/tcp 445/tcp 3306/tcp 8081/tcp

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 CMD ["/opt/quackerjack/scripts/healthcheck.sh"]

ENTRYPOINT ["/opt/quackerjack/scripts/entrypoint.sh"]
