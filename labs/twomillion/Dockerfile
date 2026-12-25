FROM ubuntu:jammy-20230624 AS base
ARG UBUNTU_SNAPSHOT=20230929T000000Z
ENV DEBIAN_FRONTEND=noninteractive TZ=UTC
RUN printf '%s\n' \
  "deb [check-valid-until=no] http://snapshot.ubuntu.com/ubuntu/$UBUNTU_SNAPSHOT/ jammy main restricted universe multiverse" \
  "deb [check-valid-until=no] http://snapshot.ubuntu.com/ubuntu/$UBUNTU_SNAPSHOT/ jammy-updates main restricted universe multiverse" \
  "deb [check-valid-until=no] http://snapshot.ubuntu.com/ubuntu/$UBUNTU_SNAPSHOT/ jammy-security main restricted universe multiverse" \
  > /etc/apt/sources.list \
  && apt-get -o Acquire::Check-Valid-Until=false -o Acquire::https::Verify-Peer=false update \
  && apt-get -o Acquire::Check-Valid-Until=false -o Acquire::https::Verify-Peer=false install -y --no-install-recommends ca-certificates \
  && apt-get -o Acquire::Check-Valid-Until=false update \
  && apt-get -o Acquire::Check-Valid-Until=false --allow-downgrades install -y --no-install-recommends \
     libc6=2.35-0ubuntu3.3 libc-bin=2.35-0ubuntu3.3 \
     curl nginx mariadb-server mariadb-client \
     php8.1-cli php8.1-fpm php8.1-mysql php8.1-mbstring php8.1-curl \
     openssl procps iproute2 iputils-ping less \
  && rm -rf /var/lib/apt/lists/*
RUN install -d -o mysql -g mysql -m 0755 /run/mysqld \
  && install -d -o root -g root -m 0755 /run/php /opt/twomillion \
  && install -d -o www-data -g www-data -m 0775 /var/www/html/VPN/user
FROM base AS target
COPY site/ /var/www/html/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/php-fpm-pool.conf /etc/php/8.1/fpm/pool.d/www.conf
COPY sql/schema.sql /opt/twomillion/schema.sql
COPY scripts/entrypoint.sh /usr/local/bin/twomillion-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/twomillion-healthcheck
RUN chown -R root:root /var/www/html \
  && chown root:www-data /var/www/html/.env \
  && chmod 0640 /var/www/html/.env \
  && chown -R www-data:www-data /var/www/html/VPN/user \
  && chmod 0775 /var/www/html/VPN/user \
  && chmod 0755 /var/www/html/VPN/gen.sh \
  && chmod 0755 /usr/local/bin/twomillion-entrypoint /usr/local/bin/twomillion-healthcheck \
  && echo '[check] nginx configuration' \
  && nginx -t \
  && echo '[check] PHP syntax' \
  && find /var/www/html -type f -name '*.php' -print0 | xargs -0 -n1 php -l \
  && echo '[check] shell syntax' \
  && bash -n /usr/local/bin/twomillion-entrypoint /usr/local/bin/twomillion-healthcheck /var/www/html/VPN/gen.sh \
  && echo '[check] Web Flag format' \
  && php -r '$e=parse_ini_file("/var/www/html/.env", false, INI_SCANNER_RAW); if (!is_array($e) || !preg_match("/^TTP\\{[a-z2-7]{16}\\}$/", $e["WEB_FLAG"] ?? "")) exit(1);' \
  && echo '[check] pinned Jammy package baseline' \
  && test "$(dpkg-query -W -f='%{Version}' libc6)" = "2.35-0ubuntu3.3"
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 CMD ["/usr/local/bin/twomillion-healthcheck"]
ENTRYPOINT ["/usr/local/bin/twomillion-entrypoint"]
