# syntax=docker/dockerfile:1.7
# OpenAdmin: authentic OpenNetAdmin v18.1.1 + MySQL + SSH + isolated internal PHP app.
FROM alpine:3.20 AS ona-source
RUN apk add --no-cache ca-certificates curl tar
RUN set -eux; \
    curl -fL --retry 4 --connect-timeout 20 --max-time 120 \
      "https://codeload.github.com/opennetadmin/ona/tar.gz/refs/tags/v18.1.1" \
      -o /tmp/ona.tar.gz; \
    mkdir -p /tmp/src /opt/ona; \
    tar -xzf /tmp/ona.tar.gz -C /tmp/src; \
    cp -a /tmp/src/ona-18.1.1/. /opt/ona/; \
    test "$(cat /opt/ona/VERSION)" = "v18.1.1"; \
    grep -Fq 'function ws_ping' /opt/ona/www/winc/tooltips.inc.php; \
    grep -Fq 'shell_exec' /opt/ona/www/winc/tooltips.inc.php; \
    test -s /opt/ona/docs/LICENSE

FROM ubuntu:18.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive TERM=xterm
COPY --from=ona-source /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
RUN test -s /etc/ssl/certs/ca-certificates.crt
RUN sed -ri 's#http://(archive|security)\.ubuntu\.com/ubuntu#https://archive.ubuntu.com/ubuntu#g' /etc/apt/sources.list \
 && grep -Fq 'https://archive.ubuntu.com/ubuntu' /etc/apt/sources.list \
 && apt-get -o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 update && apt-get -o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 install -y --no-install-recommends \
      apache2 mysql-server \
      php7.2 php7.2-cli php7.2-fpm libapache2-mod-php7.2 php7.2-mysql php7.2-gmp \
      php7.2-xml php7.2-mbstring php7.2-gd php7.2-curl php7.2-zip \
      openssh-server sudo nano curl ca-certificates iproute2 net-tools procps util-linux \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ona-source /opt/ona /opt/ona
# PHP 7.2's user-session read callback must return an empty string for a
# missing/expired session. Upstream ONA 18.1.1 returns boolean false for this
# normal case, causing session_start() to fail and the admin login to be lost.
RUN php -r '$path="/opt/ona/www/include/adodb_sessions.inc.php"; $source=file_get_contents($path); $d=chr(36); $old="if ($d"."status or $d"."rows == 0) { return false; }"; $new="if ($d"."status) { return false; }\n    if ($d"."rows == 0) { return \"\"; }"; if (substr_count($source,$old)!==1) { fwrite(STDERR,"Unexpected upstream ONA session handler source\n"); exit(1); } file_put_contents($path,str_replace($old,$new,$source));'
COPY config/ona.conf /etc/apache2/conf-available/ona.conf
COPY config/internal.conf /etc/apache2/sites-available/internal.conf
COPY config/internal-fpm.conf /etc/php/7.2/fpm/pool.d/internal.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY internal/index.php /var/www/internal/index.php
COPY internal/main.php /var/www/internal/main.php
COPY internal/logout.php /var/www/internal/logout.php
COPY scripts/entrypoint.sh /usr/local/bin/openadmin-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/openadmin-healthcheck
COPY flags/user.txt /home/joanna/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    useradd -m -s /bin/bash jimmy; \
    useradd -m -s /bin/bash joanna; \
    groupadd --system internalapp; \
    useradd --system --no-create-home --shell /usr/sbin/nologin --gid internalapp internalapp; \
    echo 'jimmy:n1nj4W4rri0R!' | chpasswd; \
    echo 'joanna:unused-openadmin-password' | chpasswd; \
    mkdir -p /home/joanna/.ssh /var/www/internal /var/log /var/lib/openadmin-internal-sessions; \
    ssh-keygen -q -m PEM -t rsa -b 2048 -N 'bloodninjas' -f /home/joanna/.ssh/id_rsa; \
    cp /home/joanna/.ssh/id_rsa.pub /home/joanna/.ssh/authorized_keys; \
    chown joanna:internalapp /home/joanna /home/joanna/.ssh; \
    chmod 0710 /home/joanna /home/joanna/.ssh; \
    chown joanna:internalapp /home/joanna/.ssh/id_rsa; \
    chmod 0640 /home/joanna/.ssh/id_rsa; \
    chown joanna:joanna /home/joanna/.ssh/authorized_keys; \
    chmod 0600 /home/joanna/.ssh/authorized_keys; \
    chown joanna:joanna /home/joanna/user.txt; \
    chmod 0600 /home/joanna/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown internalapp:internalapp /var/lib/openadmin-internal-sessions; \
    chmod 0700 /var/lib/openadmin-internal-sessions; \
    chown root:internalapp /var/www/internal; \
    chmod 0751 /var/www/internal; \
    chown root:internalapp /var/www/internal/index.php /var/www/internal/main.php /var/www/internal/logout.php; \
    chmod 0640 /var/www/internal/index.php /var/www/internal/main.php /var/www/internal/logout.php; \
    touch /var/log/ona.log; chown www-data:www-data /var/log/ona.log; \
    mkdir -p /opt/ona/www/local/config; \
    chown -R root:www-data /opt/ona; \
    chmod -R o+rX /opt/ona; \
    chmod 0775 /opt/ona/www/local/config; \
    printf '%s\n' 'joanna ALL=(ALL) NOPASSWD: /bin/nano /opt/priv' > /etc/sudoers.d/joanna; \
    chmod 0440 /etc/sudoers.d/joanna; \
    touch /opt/priv; chmod 0644 /opt/priv; \
    printf '%s\n' 'Listen 127.0.0.1:52846' >> /etc/apache2/ports.conf; \
    a2enmod rewrite proxy proxy_fcgi; a2enconf ona; a2ensite internal; \
    rm -f /etc/php/7.2/fpm/pool.d/www.conf; \
    php -r 'if (hash("sha512", "Revealed") !== "00e302ccdcf1c60b8ad50ea50cf72b939705f49f40f0dc658801b4680b7d758eebdc2e9f9ba8ba3ef8a8bb9a796d34ba2e856838ee9bdde852b8ec3b3a0523b1") exit(1);'; \
    timeout 90s service mysql start; \
    printf '\n\n\n\n\nn1nj4W4rri0R!\ndefault\nopenadmin.test\n' | timeout 120s php /opt/ona/install/installcli.php >/tmp/ona-install.log 2>&1; \
    if ! test -s /opt/ona/www/local/config/database_settings.inc.php; then cat /tmp/ona-install.log; exit 1; fi; \
    php -r 'include "/opt/ona/www/local/config/database_settings.inc.php"; $db=$ona_contexts["DEFAULT"]["databases"][0]; if (($db["db_login"] ?? "") !== "ona_sys" || ($db["db_passwd"] ?? "") !== "n1nj4W4rri0R!") exit(1);'; \
    test -s /tmp/ona-install.log; \
    service mysql stop; \
    grep -Eq '^TTP\{[a-z2-7]{16}\}$' /home/joanna/user.txt; \
    grep -Eq '^TTP\{[a-z2-7]{16}\}$' /root/root.txt; \
    php -l /var/www/internal/index.php; \
    php -l /var/www/internal/main.php; \
    php -l /var/www/internal/logout.php; \
    php-fpm7.2 -t; \
    chown -R root:www-data /opt/ona; \
    chmod 0755 /usr/local/bin/openadmin-entrypoint /usr/local/bin/openadmin-healthcheck; \
    mkdir -p /run/sshd; sshd -t; apache2ctl configtest; visudo -cf /etc/sudoers
EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=25s --timeout=12s --start-period=45s --retries=4 \
  CMD ["/usr/local/bin/openadmin-healthcheck"]
ENTRYPOINT ["/usr/local/bin/openadmin-entrypoint"]
