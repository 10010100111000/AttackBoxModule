# syntax=docker/dockerfile:1.7
FROM ubuntu:22.04 AS grav-fetch
ARG GRAV_VERSION=1.7.43
ARG PHPSYSINFO_VERSION=3.3.4
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/src
RUN curl -fsSLo grav-admin.zip "https://github.com/getgrav/grav/releases/download/${GRAV_VERSION}/grav-admin-v${GRAV_VERSION}.zip" \
 && unzip -q grav-admin.zip -d /tmp/grav \
 && test -f /tmp/grav/grav-admin/index.php \
 && curl -fsSLo phpsysinfo.zip "https://github.com/phpsysinfo/phpsysinfo/archive/refs/tags/v${PHPSYSINFO_VERSION}.zip" \
 && unzip -q phpsysinfo.zip -d /tmp/phpsysinfo \
 && test -d "/tmp/phpsysinfo/phpsysinfo-${PHPSYSINFO_VERSION}"

FROM debian:12-slim AS mailpit
ARG MAILPIT_VERSION=v1.34.1
ARG MAILPIT_SHA256=018fb5d931f8d3725ea46839622fcb89ab2440a104186c7f410a74ada04895cc
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
 && curl -fsSLo /tmp/mailpit.tar.gz "https://github.com/axllent/mailpit/releases/download/${MAILPIT_VERSION}/mailpit-linux-amd64.tar.gz" \
 && echo "${MAILPIT_SHA256}  /tmp/mailpit.tar.gz" | sha256sum -c - \
 && tar -xzf /tmp/mailpit.tar.gz -C /usr/local/bin mailpit \
 && curl -fsSLo /usr/share/doc-mailpit-license https://raw.githubusercontent.com/axllent/mailpit/${MAILPIT_VERSION}/LICENSE \
 && rm -rf /tmp/mailpit.tar.gz /var/lib/apt/lists/*

FROM scratch AS flag-seeds
COPY flags/web.txt /web.txt
COPY flags/user.txt /user.txt
COPY flags/root.txt /root.txt

FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 apache2-utils bash ca-certificates cron curl \
      openssh-server php8.1 php8.1-cli libapache2-mod-php8.1 \
      php8.1-curl php8.1-gd php8.1-mbstring php8.1-xml php8.1-zip \
      procps sudo supervisor \
 && a2enmod rewrite headers php8.1 \
 && useradd --system --no-create-home --shell /usr/sbin/nologin mailpit \
 && mkdir -p /run/sshd /var/run/sshd /var/log/race /var/www/html/racers/backup \
      /usr/local/share/race-scripts /root/conf /var/lib/race /var/lib/mailpit \
 && chown mailpit:mailpit /var/lib/mailpit \
 && chown root:www-data /var/lib/race \
 && chmod 0750 /var/lib/race \
 && rm -rf /var/lib/apt/lists/*

COPY --from=grav-fetch /tmp/grav/grav-admin/ /var/www/html/racers/
COPY site-root/index.php /var/www/html/index.php
COPY site-data/user/accounts/ /var/www/html/racers/user/accounts/
COPY site-data/user/config/ /var/www/html/racers/user/config/
COPY --from=grav-fetch /tmp/phpsysinfo/phpsysinfo-3.3.4/ /var/www/html/sysinfo/
COPY --from=mailpit /usr/local/bin/mailpit /usr/local/bin/mailpit
COPY --from=mailpit /usr/share/doc-mailpit-license /usr/share/doc/mailpit/LICENSE

COPY config/apache-racers.conf /etc/apache2/sites-available/racers.conf
COPY config/php.ini /etc/php/8.1/apache2/conf.d/99-race.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/race.conf
COPY scripts/entrypoint.sh /usr/local/bin/race-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/race-healthcheck
COPY scripts/offsite-backup.sh /usr/local/share/race-scripts/offsite-backup.sh
COPY scripts/secure-cron-runner.sh /usr/local/bin/secure-cron-runner.sh
COPY config/race-cron /etc/cron.d/race-backup
COPY config/secure-cron-runner.env /root/conf/secure-cron-runner.env

RUN set -eux; \
    a2dissite 000-default; \
    a2ensite racers; \
    groupadd --gid 1002 racers; \
    useradd --uid 1001 --create-home --shell /bin/bash max; \
    usermod -aG racers max; \
    echo 'max:ruxai0GaemaS1Rah' | chpasswd; \
    mkdir -p /home/max/bin /usr/local/share/race-scripts/backup /var/www/html/sysinfo; \
    ln -s /usr/local/share/race-scripts /home/max/race-scripts; \
    cp /usr/local/share/race-scripts/offsite-backup.sh /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chown root:racers /usr/local/share/race-scripts /usr/local/share/race-scripts/backup /usr/local/share/race-scripts/backup/offsite-backup.sh; \
    chmod 2775 /usr/local/share/race-scripts; \
    chmod 2755 /usr/local/share/race-scripts/backup; \
    chmod 0755 /usr/local/share/race-scripts/offsite-backup.sh /usr/local/bin/secure-cron-runner.sh; \
    chown root:root /usr/local/share/race-scripts/offsite-backup.sh /usr/local/bin/secure-cron-runner.sh /root/conf/secure-cron-runner.env; \
    chmod 0600 /root/conf/secure-cron-runner.env; \
    chmod 0644 /etc/cron.d/race-backup; \
    cp /var/www/html/sysinfo/phpsysinfo.ini.new /var/www/html/sysinfo/phpsysinfo.ini; \
    sed -i 's/^PLUGINS=false$/PLUGINS="PS"/' /var/www/html/sysinfo/phpsysinfo.ini; \
    sed -i 's/^SUDO_COMMANDS=false$/SUDO_COMMANDS="ps"/' /var/www/html/sysinfo/phpsysinfo.ini; \
    echo 'www-data ALL=(root) NOPASSWD: /usr/bin/ps' > /etc/sudoers.d/phpsysinfo-ps; \
    chmod 0440 /etc/sudoers.d/phpsysinfo-ps; \
    visudo -cf /etc/sudoers.d/phpsysinfo-ps; \
    htpasswd -bc /etc/apache2/race-sysinfo.htpasswd admin admin; \
    chown -R www-data:www-data /var/www/html/racers /var/www/html/sysinfo; \
    chmod 0755 /usr/local/bin/race-entrypoint /usr/local/bin/race-healthcheck; \
    curl --version | grep -q 'sftp'; \
    test "$(dpkg-query -W -f='${Version}' curl | cut -d: -f2 | cut -d- -f1)" = '7.81.0'; \
    php8.1 -m | grep -qi '^gd$'; \
    php8.1 -m | grep -qi '^zip$'; \
    php8.1 -m | grep -qi '^dom$'; \
    php8.1 -m | grep -qi '^SimpleXML$'; \
    php8.1 -m | grep -qi '^curl$'; \
    grep -q "define('GRAV_VERSION', '1.7.43')" /var/www/html/racers/system/defines.php; \
    test -f /var/www/html/racers/user/plugins/login/login.php; \
    test -f /var/www/html/racers/user/accounts/admin.yaml; \
    test -f /var/www/html/racers/user/accounts/backup.yaml; \
    test -f /var/www/html/racers/user/accounts/patrick.yaml; \
    test -f /var/www/html/racers/user/config/plugins/email.yaml; \
    test -f /var/www/html/racers/user/config/plugins/login.yaml; \
    test -x /usr/local/bin/mailpit; \
    test -d /var/lib/mailpit; \
    php8.1 -r '$y=file_get_contents("/var/www/html/racers/user/accounts/backup.yaml"); preg_match("/^hashed_password:\\s*[\\x27\\x22]?([^\\x27\\x22\\s]+)/m", $y, $m); if (!isset($m[1]) || !password_verify("Wedobackupswithsecur3password5.Noonecanhackus!", $m[1])) { fwrite(STDERR, "backup Grav password hash mismatch\n"); exit(1); }'; \
    test "$(id -nG max)" = 'max racers'; \
    test "$(md5sum /usr/local/share/race-scripts/offsite-backup.sh | cut -d' ' -f1)" = "d15804b944b40ca8540d37ed6bd80906"

COPY --from=flag-seeds --chown=0:33 --chmod=0640 /web.txt /var/lib/race/web.txt
COPY --from=flag-seeds --chown=0:1001 --chmod=0640 /user.txt /home/max/user.txt
COPY --from=flag-seeds --chown=0:0 --chmod=0600 /root.txt /root/root.txt


EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["/usr/local/bin/race-healthcheck"]
ENTRYPOINT ["/usr/local/bin/race-entrypoint"]
