# syntax=docker/dockerfile:1.7
FROM rust:1.85.0-bookworm AS below-build
ARG BELOW_COMMIT=717fea0ac202f9279ce5f66de2452c2db3791416
RUN apt-get update \
 && apt-get install -y --no-install-recommends bpftool build-essential ca-certificates clang-15 git libelf-dev libncurses-dev libssl-dev m4 pkg-config python3 zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch v0.8.0 https://github.com/facebookincubator/below.git /src \
 && test "$(git -C /src rev-parse HEAD)" = "$BELOW_COMMIT"
WORKDIR /src
ENV CLANG=clang-15
RUN rustup component add rustfmt
RUN cargo build --locked --release --package below \
 && strip target/release/below \
 && test -x target/release/below

FROM ubuntu:24.04 AS roundcube-build
ARG ROUNDCUBE_VERSION=1.6.10
ARG ROUNDCUBE_SHA256=03cfac2f494dd99c25c35efb0ad4d333f248e32f25f4204fbc8f2731bfbaf0e4
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl tar \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fsSLo /tmp/roundcube.tar.gz "https://github.com/roundcube/roundcubemail/releases/download/${ROUNDCUBE_VERSION}/roundcubemail-${ROUNDCUBE_VERSION}-complete.tar.gz" \
 && echo "${ROUNDCUBE_SHA256}  /tmp/roundcube.tar.gz" | sha256sum -c - \
 && tar -xzf /tmp/roundcube.tar.gz -C /opt \
 && test -s "/opt/roundcubemail-${ROUNDCUBE_VERSION}/index.php" \
 && test -s "/opt/roundcubemail-${ROUNDCUBE_VERSION}/composer.lock" \
 && rm -f /tmp/roundcube.tar.gz

FROM ubuntu:24.04 AS runtime
ARG DEBIAN_FRONTEND=noninteractive
ENV DEBIAN_FRONTEND=noninteractive TZ=UTC
RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && chmod 0755 /usr/sbin/policy-rc.d \
 && echo "postfix postfix/mailname string mail.outbound.test" | debconf-set-selections \
 && echo "postfix postfix/main_mailer_type select Internet Site" | debconf-set-selections \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl dovecot-core dovecot-imapd libelf1t64 libncursesw6 libssl3t64 mariadb-client mariadb-server \
      netcat-openbsd nginx openssh-server php8.3-cli php8.3-curl php8.3-fpm php8.3-gd php8.3-intl \
      php8.3-mbstring php8.3-mysql php8.3-opcache php8.3-xml php8.3-zip postfix procps sudo zlib1g \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /var/log/apt/* \
 && rm -f /usr/bin/aria_chk /usr/bin/aria_read_log /usr/bin/aria_pack /usr/bin/aria_ftdump /usr/bin/aria_dump_log \
      /usr/bin/mariadb-binlog /usr/bin/mariadb-upgrade /usr/bin/mariadb-dump /usr/bin/mariadb-slap \
      /usr/bin/mariadb-check /usr/bin/mariadb-import /usr/bin/mariadb-show /usr/bin/perror \
      /usr/bin/myisamchk /usr/bin/myisampack /usr/bin/myisam_ftdump /usr/bin/myisamlog \
 && find /usr/share/doc -mindepth 2 -type f ! -name copyright -delete \
 && find /usr/share/doc -mindepth 1 -type d -empty -delete \
 && rm -rf /usr/share/man/* /usr/share/info/* /usr/share/lintian/* \
 && find /var/lib/mysql -mindepth 1 -maxdepth 1 -exec rm -rf {} + \
 && chown mysql:mysql /var/lib/mysql \
 && rm -f /usr/sbin/policy-rc.d
COPY --from=roundcube-build /opt/roundcubemail-1.6.10 /var/www/roundcube
COPY --from=below-build /src/target/release/below /usr/bin/below

COPY config/roundcube/config.inc.php /var/www/roundcube/config/config.inc.php
COPY config/nginx/default.conf /etc/nginx/sites-available/default
COPY config/php/roundcube.ini /etc/php/8.3/fpm/conf.d/99-outbound.ini
COPY config/php/www.conf /etc/php/8.3/fpm/pool.d/www.conf
COPY config/php/roundcube.ini /etc/php/8.3/cli/conf.d/99-outbound.ini
COPY config/mariadb/50-server.cnf /etc/mysql/mariadb.conf.d/50-server.cnf
COPY config/dovecot/dovecot.conf /etc/dovecot/dovecot.conf
COPY config/dovecot/10-auth.conf /etc/dovecot/conf.d/10-auth.conf
COPY config/dovecot/10-mail.conf /etc/dovecot/conf.d/10-mail.conf
COPY config/dovecot/10-ssl.conf /etc/dovecot/conf.d/10-ssl.conf
COPY config/dovecot/99-outbound.conf /etc/dovecot/conf.d/99-outbound.conf
COPY config/seed.env /etc/outbound/seed.env
COPY config/postfix/main.cf /etc/postfix/main.cf
COPY config/postfix/master.cf /tmp/outbound-submission.cf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers-outbound /etc/sudoers.d/outbound
COPY scripts/entrypoint.sh /usr/local/bin/outbound-entrypoint
COPY scripts/seed_jacob_session.sh /usr/local/bin/outbound-seed-jacob-session
COPY scripts/healthcheck.sh /usr/local/bin/outbound-healthcheck
COPY mail/ /opt/outbound/mail/
COPY flags/web.txt /opt/outbound/flags/web.txt
COPY flags/mail.txt /opt/outbound/flags/mail.txt
COPY flags/user.txt /opt/outbound/flags/user.txt
COPY flags/root.txt /opt/outbound/flags/root.txt

RUN set -eu; \
    cat /tmp/outbound-submission.cf >> /etc/postfix/master.cf; \
    rm -f /tmp/outbound-submission.cf; \
    if getent passwd 1000 >/dev/null; then existing_user="$(getent passwd 1000 | cut -d: -f1)"; userdel -r "$existing_user"; fi; \
    useradd --uid 1000 --create-home --home-dir /home/tyler --shell /bin/bash tyler; \
    useradd --uid 1001 --create-home --home-dir /home/jacob --shell /bin/bash jacob; \
    useradd --uid 1002 --create-home --home-dir /home/mel --shell /bin/bash mel; \
    passwd -l tyler; \
    set -a; . /etc/outbound/seed.env; set +a; \
    printf 'jacob:%s\n' "$OUTBOUND_JACOB_SSH_PASSWORD" | chpasswd; \
    passwd -l mel; \
    chown root:root /etc/outbound/seed.env; chmod 0600 /etc/outbound/seed.env; \
    tyler_hash="$(doveadm pw -s SHA512-CRYPT -p "$OUTBOUND_TYLER_MAIL_PASSWORD")"; \
    jacob_hash="$(doveadm pw -s SHA512-CRYPT -p "$OUTBOUND_JACOB_MAIL_PASSWORD")"; \
    printf 'tyler:%s\njacob:%s\n' "$tyler_hash" "$jacob_hash" > /etc/dovecot/users; \
    chown root:dovecot /etc/dovecot/users; \
    chmod 0640 /etc/dovecot/users; \
    chmod 0600 /etc/outbound/seed.env; \
    unset OUTBOUND_TYLER_MAIL_PASSWORD OUTBOUND_JACOB_MAIL_PASSWORD OUTBOUND_JACOB_SSH_PASSWORD tyler_hash jacob_hash; \
    getent group users >/dev/null || groupadd --gid 100 users; \
    usermod -aG users jacob; \
    install -d -o tyler -g tyler -m 0700 /home/tyler/Maildir; \
    install -d -o tyler -g tyler -m 0700 /home/tyler/Maildir/cur /home/tyler/Maildir/new /home/tyler/Maildir/tmp; \
    install -d -o jacob -g jacob -m 0700 /home/jacob/Maildir; \
    install -d -o jacob -g jacob -m 0700 /home/jacob/Maildir/cur /home/jacob/Maildir/new /home/jacob/Maildir/tmp; \
    install -d -o mel -g mel -m 0700 /home/mel/Maildir; \
    install -d -o mel -g mel -m 0700 /home/mel/Maildir/cur /home/mel/Maildir/new /home/mel/Maildir/tmp; \
    install -d -o root -g root -m 0700 /opt/outbound/flags; \
    chmod 0600 /opt/outbound/flags/*.txt; \
    install -o root -g jacob -m 0640 /opt/outbound/flags/user.txt /home/jacob/user.txt; \
    install -o root -g root -m 0600 /opt/outbound/flags/root.txt /root/root.txt; \
    chown -R root:www-data /var/www/roundcube; \
    find /var/www/roundcube -type d -exec chmod 0750 {} +; \
    find /var/www/roundcube -type f -exec chmod 0640 {} +; \
    chmod 0750 /var/www/roundcube/bin/*.sh; \
    test -x /var/www/roundcube/bin/decrypt.sh; \
    install -d -o www-data -g www-data -m 0750 /var/www/roundcube/logs /var/www/roundcube/temp; \
    chown root:www-data /var/www/roundcube/config/config.inc.php; \
    chmod 0640 /var/www/roundcube/config/config.inc.php; \
    install -d -o root -g root -m 0755 /run/sshd /run/php /run/mysqld; \
    install -d -o postfix -g postfix -m 0750 /var/spool/postfix/private; \
    chmod 0440 /etc/sudoers.d/outbound; \
    visudo -cf /etc/sudoers.d/outbound; \
    chmod 0755 /usr/local/bin/outbound-entrypoint /usr/local/bin/outbound-seed-jacob-session /usr/local/bin/outbound-healthcheck; \
    chmod 0750 /home/jacob /home/tyler /home/mel; \
    rm -rf /var/log/below; \
    nginx -t; \
    php-fpm8.3 -t; \
    doveconf -n >/dev/null; \
    postconf -n >/dev/null; \
    postfix check; \
    below --help >/dev/null

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=10s --start-period=90s --retries=3 CMD ["/usr/local/bin/outbound-healthcheck"]
ENTRYPOINT ["/usr/local/bin/outbound-entrypoint"]
