FROM debian:bookworm-slim AS source
ARG OSTICKET_COMMIT=f1e9e88a1d159ce0e9531c4984aa5ac7257e3820
ARG MATTERMOST_VERSION=5.30.0
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl tar gzip && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /src/osticket /opt/mattermost \
 && curl -fsSL "https://codeload.github.com/osTicket/osTicket/tar.gz/${OSTICKET_COMMIT}" | tar -xz --strip-components=1 -C /src/osticket \
 && test -f /src/osticket/include/class.ticket.php && test -f /src/osticket/api/pipe.php
RUN curl -fsSL --retry 3 "https://releases.mattermost.com/${MATTERMOST_VERSION}/mattermost-team-${MATTERMOST_VERSION}-linux-amd64.tar.gz" -o /tmp/mattermost.tar.gz \
 && tar -xzf /tmp/mattermost.tar.gz -C /opt \
 && test -x /opt/mattermost/bin/mattermost \
 && rm -rf /opt/mattermost/prepackaged_plugins \
 && rm -f /tmp/mattermost.tar.gz

FROM debian:buster-slim AS runtime
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8
WORKDIR /opt/delivery
RUN groupadd --system mattermost \
 && useradd --system --gid mattermost --home-dir /opt/mattermost --shell /usr/sbin/nologin mattermost \
 && useradd --create-home --home-dir /home/maildeliverer --shell /bin/bash maildeliverer
RUN printf '%s\n' 'deb http://archive.debian.org/debian buster main' 'deb http://archive.debian.org/debian-security buster/updates main' > /etc/apt/sources.list \
 && printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99archive \
 && echo 'postfix postfix/main_mailer_type select Internet Site' | debconf-set-selections \
 && echo 'postfix postfix/mailname string delivery.trytopwn.test' | debconf-set-selections \
 && apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl nginx \
      php7.3-cli php7.3-fpm php7.3-mysql php7.3-gd php7.3-mbstring php7.3-xml php7.3-curl php7.3-intl php7.3-zip php7.3-gettext php7.3-imap \
      mariadb-server mariadb-client postfix supervisor openssh-server python3 python3-pymysql iproute2 \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /usr/share/doc/* /usr/share/man/* /usr/share/locale/*
COPY --chown=www-data:www-data --from=source /src/osticket /var/www/osticket
COPY --chown=mattermost:mattermost --from=source /opt/mattermost /opt/mattermost
COPY --chown=www-data:www-data public/ /var/www/delivery/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY --chown=mattermost:mattermost config/mattermost.json /opt/mattermost/config/config.json
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/postfix-master.cf /tmp/delivery-master.cf
COPY config/postfix-transport-regexp /etc/postfix/transport-regexp
COPY config/postfix-local-recipient-regexp /etc/postfix/local-recipient-regexp
COPY config/ssh/sshd_config /etc/ssh/sshd_config
COPY scripts/patch_osticket.py /usr/local/bin/patch_osticket.py
COPY scripts/entrypoint.sh /usr/local/bin/delivery-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/delivery-healthcheck
COPY scripts/delivery-ticket-pipe.py /usr/local/bin/delivery-ticket-pipe.py
COPY scripts/seed_mattermost.py /usr/local/bin/delivery-seed-mattermost.py
COPY flags/ /opt/delivery/flags/
RUN set -eux; cat /tmp/delivery-master.cf >> /etc/postfix/master.cf; rm -f /tmp/delivery-master.cf; \
    ln -sf /usr/bin/mysql /usr/bin/mariadb; \
    mkdir -p /run/php /run/sshd /run/mysqld /var/log/supervisor /var/lib/delivery; \
    install -d -o mattermost -g mattermost -m 0750 /opt/mattermost/data /opt/mattermost/logs /opt/mattermost/plugins /opt/mattermost/client/plugins /opt/mattermost/prepackaged_plugins; \
    install -d -o www-data -g www-data -m 0750 /var/www/osticket/include; \
    chmod 0755 /usr/local/bin/delivery-entrypoint /usr/local/bin/delivery-healthcheck /usr/local/bin/delivery-ticket-pipe.py /usr/local/bin/delivery-seed-mattermost.py; \
    ln -s /usr/bin/mysqladmin /usr/bin/mariadb-admin; \
    php -v | head -n 1; php -m | grep -E '^(curl|gd|gettext|intl|mbstring|mysqli|pdo_mysql|xml|zip)$'; nginx -t
EXPOSE 22/tcp 80/tcp 8065/tcp
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=4 CMD ["/usr/local/bin/delivery-healthcheck"]
ENTRYPOINT ["/usr/local/bin/delivery-entrypoint"]
