FROM golang:1.23-bookworm AS go-build
WORKDIR /src
COPY redis_connector_dev.go .
RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o /out/redis_connector_dev redis_connector_dev.go

FROM linuxcontainers/debian-slim:11.2
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN rm -f /etc/apt/sources.list /etc/apt/sources.list.d/* \
 && printf '%s\n' \
   'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20220401T000000Z/ bullseye main' \
   'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20220401T000000Z/ bullseye-proposed-updates main' \
   'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20220215T000000Z/ bullseye main' \
   > /etc/apt/sources.list \
 && printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot \
 && printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d \
 && chmod 0755 /usr/sbin/policy-rc.d \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
   ca-certificates curl openssl nginx \
   php7.4-cli php7.4-fpm php7.4-mysql php7.4-mbstring php7.4-xml \
   mariadb-server-10.5=1:10.5.15-0+deb11u1 mariadb-client-10.5=1:10.5.15-0+deb11u1 openssh-server cron \
   python3 python3-pip procps iproute2 \
   redis-server=5:6.0.15-1 redis-tools=5:6.0.15-1 liblua5.1-0 \
 && mariadbd --version | grep -q '10.5.15' \
 && apt-mark hold redis-server redis-tools \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /etc/apt/apt.conf.d/99snapshot /usr/sbin/policy-rc.d
COPY requirements.txt /opt/shared/requirements.txt
RUN pip3 install --no-cache-dir -r /opt/shared/requirements.txt
COPY --from=go-build /out/redis_connector_dev /usr/local/bin/redis_connector_dev
COPY app/ /var/www/shared/
COPY database/init.sql /opt/shared/init.sql
COPY flags/ /opt/shared/flags/
COPY nginx.conf /etc/nginx/sites-available/shared
COPY redis.conf /etc/redis/redis.conf
COPY sshd_config /etc/ssh/sshd_config
COPY entrypoint.sh /usr/local/bin/shared-entrypoint
COPY cleanup.sh /root/c.sh
RUN set -eux; \
 groupadd --gid 1000 james_mason; \
 groupadd --gid 1001 developer; \
 groupadd --gid 1002 dan_smith; \
 groupadd --gid 1003 sysadmin; \
 useradd --uid 1000 --gid 1000 --groups developer --create-home --shell /bin/bash james_mason; \
 useradd --uid 1001 --gid 1002 --groups developer,sysadmin --create-home --shell /bin/bash dan_smith; \
 echo 'james_mason:Soleil101' | chpasswd; \
 echo "dan_smith:$(openssl rand -hex 32)" | chpasswd; \
 install -d -o root -g developer -m 0770 /opt/scripts_review; \
 chown root:sysadmin /usr/local/bin/redis_connector_dev; \
 chmod 0750 /usr/local/bin/redis_connector_dev; \
 chown -R root:root /var/www/shared; \
 find /var/www/shared -type d -exec chmod 0755 {} \;; \
 find /var/www/shared -type f -exec chmod 0644 {} \;; \
 install -d -o root -g root -m 0700 /opt/shared/flags; \
 chown root:root /opt/shared/flags/*; \
 chmod 0400 /opt/shared/flags/*; \
 mkdir -p /run/sshd /run/php /run/mysqld /etc/nginx/ssl /var/lib/redis; \
 chown root:root /var/lib/redis; chmod 0755 /var/lib/redis; \
 openssl req -x509 -nodes -newkey rsa:2048 -days 3650 \
   -keyout /etc/nginx/ssl/shared.key -out /etc/nginx/ssl/shared.crt \
   -subj '/CN=*.shared.trytopwn.test' \
   -addext 'subjectAltName=DNS:shared.trytopwn.test,DNS:checkout.shared.trytopwn.test,DNS:www.shared.trytopwn.test'; \
 rm -f /etc/nginx/sites-enabled/default; \
 ln -s /etc/nginx/sites-available/shared /etc/nginx/sites-enabled/shared; \
 printf '%s\n' '* * * * * dan_smith /bin/sh -c "/usr/bin/pkill ipython >/dev/null 2>&1 || true; cd /opt/scripts_review && /usr/local/bin/ipython </dev/null >/dev/null 2>&1"' '* * * * * root /root/c.sh' > /etc/cron.d/shared-ipython; \
 chmod 0700 /root/c.sh; \
 chmod 0644 /etc/cron.d/shared-ipython; \
 chmod 0755 /usr/local/bin/shared-entrypoint; \
 ssh-keygen -A
EXPOSE 22 80 443
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s --retries=8 CMD bash -ec 'curl -kfsS --resolve shared.trytopwn.test:443:127.0.0.1 https://shared.trytopwn.test/health.php | grep -qx ok && curl -kfsS --resolve checkout.shared.trytopwn.test:443:127.0.0.1 https://checkout.shared.trytopwn.test/health.php | grep -qx ok && mariadb-admin --protocol=socket -uroot ping --silent && REDISCLI_AUTH="F2WHqJUz2WEz=Gqq" redis-cli -h 127.0.0.1 ping | grep -qx PONG'
ENTRYPOINT ["/usr/local/bin/shared-entrypoint"]
