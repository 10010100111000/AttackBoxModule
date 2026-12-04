# syntax=docker/dockerfile:1.7
# Erlang/OTP 27.3.2 is deliberately retained for the isolated SSH training target.
# CrushFTP is proprietary: supply an authorized archive as BuildKit secret
# "crushftp_archive". It is never committed to this repository.
FROM ubuntu:22.04 AS otp-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl build-essential autoconf m4 \
      libssl-dev libncurses-dev zlib1g-dev libzstd-dev \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp
RUN curl -fsSL "https://codeload.github.com/erlang/otp/tar.gz/7b8942ef7b540bbd1393999e56d0e96b6ab3c276" -o otp.tar.gz \
 && tar -xzf otp.tar.gz \
 && mv otp-7b8942ef7b540bbd1393999e56d0e96b6ab3c276 otp
WORKDIR /tmp/otp
RUN ./configure --prefix=/opt/erlang \
      --without-javac --without-wx --without-odbc --without-et \
      --without-debugger --without-observer --without-common_test \
      --without-diameter --without-megaco --without-snmp \
 && make -j2 \
 && make install

FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/opt/erlang/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    CRUSHFTP_ADMIN_PASSWORD="SoulmateAdmin2026"
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl tini unzip procps iproute2 util-linux findutils sqlite3 \
      nginx openssh-server \
      php8.1-cli php8.1-fpm php8.1-sqlite3 php8.1-mbstring php8.1-xml \
      openjdk-17-jre-headless libncurses6 libtinfo6 libssl3 libstdc++6 zlib1g libzstd1 \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
COPY --from=otp-build /opt/erlang /opt/erlang
RUN useradd --system --home /opt/crushftp --shell /usr/sbin/nologin crushftp \
 && useradd --create-home --uid 1000 --shell /bin/bash ben \
 && groupadd --system webupload \
 && usermod -a -G webupload www-data \
 && usermod -a -G webupload crushftp \
 && printf 'ben:HouseH0ldings998\n' | chpasswd \
 && install -d -o root -g root -m 0755 /run/sshd \
 && install -d -o root -g www-data -m 0775 /var/www/soulmate.htb \
 && install -d -o root -g webupload -m 0775 /var/www/soulmate.htb/public \
 && install -d -o www-data -g www-data -m 0750 /var/www/soulmate.htb/data \
 && install -d -o www-data -g www-data -m 0775 /var/www/soulmate.htb/public/assets/images/profiles \
 && install -d -o root -g www-data -m 0750 /usr/local/lib/erlang_login \
 && install -d -o crushftp -g crushftp -m 0750 /opt/crushftp /opt/crushftp/flags \
 && install -d -o ben -g ben -m 0750 /home/ben \
 && install -d -o ben -g ben -m 0700 /home/ben/.ssh
COPY src/ /var/www/soulmate.htb/src/
COPY public/ /var/www/soulmate.htb/public/
COPY scripts/init-db.php /var/www/soulmate.htb/scripts/init-db.php
COPY erlang/start.escript /usr/local/lib/erlang_login/start.escript
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/bin/soulmate-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/soulmate-healthcheck
COPY scripts/provision-crushftp.sh /usr/local/bin/soulmate-provision-crushftp
ARG FLAG_RELEASE=0.1.0
ARG CRUSHFTP_REQUIRED=0
ARG CRUSHFTP_SHA256
RUN --mount=type=bind,source=flags,target=/tmp/soulmate-flags,readonly \
    --mount=type=secret,id=crushftp_archive,target=/tmp/CrushFTP.zip,required=false \
    set -eu; \
    install -D -o crushftp -g crushftp -m 0640 /tmp/soulmate-flags/admin.txt /opt/crushftp/flags/admin.txt; \
    runuser -u www-data -- env FLAG_RELEASE="$FLAG_RELEASE" php -r '$m=json_decode(file_get_contents("/tmp/soulmate-flags/releases/".getenv("FLAG_RELEASE").".json"),true,512,JSON_THROW_ON_ERROR); putenv("SOULMATE_WEB_FLAG=".$m["flags"]["web"]); require "/var/www/soulmate.htb/scripts/init-db.php";'; \
    install -D -o root -g ben -m 0640 /tmp/soulmate-flags/user.txt /home/ben/user.txt; \
    install -D -o root -g root -m 0600 /tmp/soulmate-flags/root.txt /root/root.txt; \
    credential_flag="$(FLAG_RELEASE="$FLAG_RELEASE" php -r '$m=json_decode(file_get_contents("/tmp/soulmate-flags/releases/".getenv("FLAG_RELEASE").".json"),true,512,JSON_THROW_ON_ERROR); echo $m["flags"]["credential"];')"; \
    grep -Fqx "%% TTP_CREDENTIAL_FLAG: $credential_flag" /usr/local/lib/erlang_login/start.escript; \
    if [ -s /tmp/CrushFTP.zip ]; then \
      if [ -z "$CRUSHFTP_SHA256" ]; then echo "CRUSHFTP_SHA256 is required when supplying the proprietary archive" >&2; exit 1; fi; \
      echo "$CRUSHFTP_SHA256  /tmp/CrushFTP.zip" | sha256sum -c -; \
      unzip -q /tmp/CrushFTP.zip -d /opt/crushftp; \
      jar_path="$(find /opt/crushftp -type f -name CrushFTP.jar -print -quit)"; \
      if [ -z "$jar_path" ]; then echo "CrushFTP.jar not found in supplied archive" >&2; exit 1; fi; \
      jar_dir="$(dirname "$jar_path")"; \
      if [ "$jar_dir" != "/opt/crushftp" ]; then cp -a "$jar_dir"/. /opt/crushftp/; fi; \
      chown -R crushftp:crushftp /opt/crushftp; \
    elif [ "$CRUSHFTP_REQUIRED" = "1" ]; then \
      echo "A licensed CrushFTP archive is required for the full target image" >&2; exit 1; \
    else \
      echo "NOTICE: building core-only image; CrushFTP is not installed and this is not a deployable Soulmate target"; \
    fi; \
    chown -R root:root /var/www/soulmate.htb/src; \
    chown -R root:webupload /var/www/soulmate.htb/public; \
    find /var/www/soulmate.htb/src /var/www/soulmate.htb/public -type f -exec chmod 0644 {} \;; \
    find /var/www/soulmate.htb/public -type d -exec chmod 2775 {} \;; \
    chown -R www-data:www-data /var/www/soulmate.htb/data /var/www/soulmate.htb/public/assets/images/profiles; \
    chmod 0750 /var/www/soulmate.htb/data; \
    chown root:www-data /usr/local/lib/erlang_login/start.escript; chmod 0640 /usr/local/lib/erlang_login/start.escript; \
    chown root:root /usr/local/bin/soulmate-entrypoint /usr/local/bin/soulmate-healthcheck /usr/local/bin/soulmate-provision-crushftp; \
    chmod 0755 /usr/local/bin/soulmate-entrypoint /usr/local/bin/soulmate-healthcheck /usr/local/bin/soulmate-provision-crushftp; \
    chmod 0644 /etc/ssh/sshd_config; \
    sed -i 's|^listen = .*|listen = 127.0.0.1:9000|' /etc/php/8.1/fpm/pool.d/www.conf; \
    nginx -t; \
    test "$(cat /opt/erlang/lib/erlang/releases/27/OTP_VERSION)" = "27.3.2"; \
    /opt/erlang/bin/erl -noshell -eval 'io:format("~s~n",[erlang:system_info(system_version)]),halt().' | grep -q 'erts-15.2.5'
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=6s --start-period=420s --retries=5 CMD ["/usr/local/bin/soulmate-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/soulmate-entrypoint"]
