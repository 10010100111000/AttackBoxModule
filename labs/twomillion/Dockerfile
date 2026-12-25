FROM --platform=linux/amd64 ubuntu:jammy-20230624 AS base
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
     openssh-server openssl procps iproute2 iputils-ping netcat-openbsd less \
  && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 1000 admin \
  && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash admin \
  && echo 'admin:SuperDuperPass123' | chpasswd \
  && usermod --shell /bin/bash www-data \
  && install -d -o mysql -g mysql -m 0755 /run/mysqld \
  && install -d -o root -g root -m 0755 /run/sshd /run/php \
  && install -d -o www-data -g www-data -m 0775 /var/www/html/VPN/user \
  && install -d -o root -g root -m 0755 /opt/twomillion /opt/looney

FROM base AS exploit-builder
RUN apt-get -o Acquire::Check-Valid-Until=false update \
  && apt-get install -y --no-install-recommends gcc binutils python3 libc6-dev \
  && rm -rf /var/lib/apt/lists/*
WORKDIR /src/looney
COPY root/looney/ ./
RUN gcc -O2 -Wall -Wextra -o exp exp.c \
  && python3 gen_libc.py \
  && test -s exp \
  && test -s libc.so.6

FROM base AS target
COPY --from=exploit-builder /src/looney/exp /opt/looney/exp
COPY --from=exploit-builder /src/looney/libc.so.6 /opt/looney/libc.so.6
COPY root/looney/ /opt/looney/source/
COPY site/ /var/www/html/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/php-fpm-pool.conf /etc/php/8.1/fpm/pool.d/www.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY sql/schema.sql /opt/twomillion/schema.sql
COPY root/admin-mail /var/mail/admin
COPY flags/releases/1.0.0.json /opt/twomillion/flags-release.json
COPY flags/web.txt /opt/twomillion/web.txt
COPY flags/user.txt /opt/twomillion/user.txt
COPY flags/root.txt /opt/twomillion/root.txt
COPY scripts/entrypoint.sh /usr/local/bin/twomillion-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/twomillion-healthcheck

RUN chown -R root:root /var/www/html \
  && chown root:www-data /var/www/html/.env \
  && chmod 0640 /var/www/html/.env \
  && chown -R www-data:www-data /var/www/html/VPN/user \
  && chmod 0775 /var/www/html/VPN/user \
  && chmod 0755 /var/www/html/VPN/gen.sh \
  && chown admin:admin /var/mail/admin \
  && chmod 0600 /var/mail/admin \
  && install -o root -g admin -m 0640 /opt/twomillion/user.txt /home/admin/user.txt \
  && install -o root -g root -m 0600 /opt/twomillion/root.txt /root/root.txt \
  && chown -R admin:admin /opt/looney \
  && chmod 0755 /opt/looney/exp /opt/looney/libc.so.6 \
  && chmod 0644 /opt/looney/source/* \
  && chmod 0755 /usr/local/bin/twomillion-entrypoint /usr/local/bin/twomillion-healthcheck \
  && echo '[check] nginx configuration' \
  && nginx -t \
  && echo '[check] PHP syntax' \
  && find /var/www/html -type f -name '*.php' -print0 | xargs -0 -n1 php -l \
  && echo '[check] shell syntax' \
  && bash -n /usr/local/bin/twomillion-entrypoint /usr/local/bin/twomillion-healthcheck /var/www/html/VPN/gen.sh \
  && echo '[check] release flag consistency' \
  && php -r '$m=json_decode(file_get_contents("/opt/twomillion/flags-release.json"), true); $e=parse_ini_file("/var/www/html/.env", false, INI_SCANNER_RAW); $f=$m["flags"] ?? []; if (count($f) !== 3 || count(array_unique(array_values($f))) !== 3 || ($e["WEB_FLAG"] ?? null) !== ($f["web"] ?? null) || trim(file_get_contents("/opt/twomillion/web.txt")) !== ($f["web"] ?? null) || trim(file_get_contents("/home/admin/user.txt")) !== ($f["user"] ?? null) || trim(file_get_contents("/root/root.txt")) !== ($f["root"] ?? null)) exit(1); foreach ($f as $flag) { if (!preg_match("/^TTP\\{[a-z2-7]{16}\\}$/", $flag)) exit(1); }' \
  && echo '[check] SSH daemon configuration' \
  && /usr/sbin/sshd -t \
  && echo '[check] pinned runtime versions' \
  && test "$(dpkg --print-architecture)" = "amd64" \
  && test "$(uname -m)" = "x86_64" \
  && test "$(ldd --version | head -n1 | awk '{print $NF}')" = "2.35" \
  && test "$(dpkg-query -W -f='${Version}' libc6)" = "2.35-0ubuntu3.3" \
  && echo '[check] SUID su prerequisite' \
  && chown root:root /usr/bin/su \
  && chmod 4755 /usr/bin/su \
  && su_mode="$(stat -c '%a' /usr/bin/su)" \
  && echo "[check] /usr/bin/su mode=$su_mode" \
  && test "${su_mode#4}" != "$su_mode"

EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 CMD ["/usr/local/bin/twomillion-healthcheck"]
ENTRYPOINT ["/usr/local/bin/twomillion-entrypoint"]
