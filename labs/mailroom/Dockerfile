FROM debian:bookworm-slim AS ptrace-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
COPY scripts/ptrace_any.c /tmp/ptrace_any.c
RUN mkdir -p /out/usr/local/lib && gcc -O2 -Wall -Wextra -fPIC -shared -o /out/usr/local/lib/libmailroom-ptrace.so /tmp/ptrace_any.c

FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive
ENV NODE_PATH=/opt/mailroom/reviewer/node_modules

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl gnupg \
    && install -d -m 0755 /usr/share/keyrings \
    && curl -fsSL https://pgp.mongodb.com/server-7.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg] https://repo.mongodb.org/apt/debian bookworm/mongodb-org/7.0 main" > /etc/apt/sources.list.d/mongodb-org-7.0.list \
    && printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
    && chmod 0755 /usr/sbin/policy-rc.d \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
       mongodb-org-server mongodb-mongosh \
       apache2 libapache2-mod-php php-cli php-curl php-mbstring php-mongodb php-xml php-zip composer unzip \
       git openssh-server strace kpcli=3.8.1-1.1 openssl \
       python3 python3-venv procps iproute2 chromium nodejs npm xz-utils util-linux \
    && rm -f /usr/sbin/policy-rc.d \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSLO https://dl.gitea.com/gitea/1.22.0/gitea-1.22.0-linux-amd64.xz \
    && curl -fsSLO https://dl.gitea.com/gitea/1.22.0/gitea-1.22.0-linux-amd64.xz.sha256 \
    && sha256sum -c gitea-1.22.0-linux-amd64.xz.sha256 \
    && unxz gitea-1.22.0-linux-amd64.xz \
    && install -m 0755 gitea-1.22.0-linux-amd64 /usr/local/bin/gitea \
    && rm -f gitea-1.22.0-linux-amd64 gitea-1.22.0-linux-amd64.xz.sha256

RUN groupadd --system gitea \
    && groupadd --system mailroom-mail \
    && useradd --system --home /var/lib/gitea --shell /bin/bash --gid gitea gitea \
    && useradd --create-home --shell /bin/bash tristan \
    && useradd --create-home --shell /bin/bash matthew \
    && useradd --system --create-home --shell /usr/sbin/nologin reviewbot \
    && usermod -aG mailroom-mail www-data \
    && usermod -aG mailroom-mail tristan \
    && mkdir -p /etc/gitea /var/lib/gitea/data /var/lib/gitea/custom /var/lib/mailroom \
       /var/www/mailroom/public /var/www/mailroom/inquiries /var/www/staffroom \
       /var/mail /run/sshd /opt/mailroom/app /opt/mailroom/scripts /opt/mailroom/flags \
       /opt/mailroom/reviewer /data/db \
    && chown -R gitea:gitea /etc/gitea /var/lib/gitea \
    && chown -R www-data:www-data /var/www/mailroom /var/www/staffroom \
    && chmod 0755 /var/mail

COPY app/composer.json /opt/mailroom/app/composer.json
RUN composer install --working-dir=/opt/mailroom/app --no-dev --no-interaction --prefer-dist --classmap-authoritative

RUN python3 -m venv /opt/mailroom/venv \
    && /opt/mailroom/venv/bin/pip install --no-cache-dir pykeepass==4.1.0.post1

RUN npm install --prefix /opt/mailroom/reviewer --omit=dev --no-audit --no-fund \
    mongodb@6.6.2 playwright-core@1.56.0

COPY app/bootstrap.php /opt/mailroom/app/bootstrap.php
COPY app/public/ /var/www/mailroom/public/
COPY app/staff/ /opt/mailroom/app/staff/
COPY scripts/ /opt/mailroom/scripts/
COPY scripts/chromium-reviewer.js /opt/mailroom/reviewer/chromium-reviewer.js
COPY flags/user.txt flags/root.txt flags/web.txt /opt/mailroom/flags/
COPY config/apache-vhosts.conf /etc/apache2/sites-available/mailroom.conf
COPY config/gitea-app.ini /etc/gitea/app.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY --from=ptrace-build /out/usr/local/lib/libmailroom-ptrace.so /usr/local/lib/libmailroom-ptrace.so

RUN a2enmod headers proxy proxy_http rewrite \
    && a2dissite 000-default \
    && a2ensite mailroom \
    && chmod 0755 /opt/mailroom/scripts/entrypoint.sh \
    && chown -R root:root /opt/mailroom/scripts /opt/mailroom/flags \
    && chmod 0700 /opt/mailroom/scripts /opt/mailroom/flags \
    && chmod 0644 /usr/local/lib/libmailroom-ptrace.so /opt/mailroom/reviewer/chromium-reviewer.js \
    && chown root:gitea /etc/gitea/app.ini \
    && chmod 0640 /etc/gitea/app.ini \
    && chmod 0644 /etc/ssh/sshd_config \
                && dpkg-query -W kpcli | grep -F '3.8.1-1.1'

EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s --retries=6 \
    CMD curl -fsS -H 'Host: mailroom.trytopwn.test' http://127.0.0.1/health.php >/dev/null && curl -fsS -H 'Host: git.mailroom.trytopwn.test' http://127.0.0.1:3000/ >/dev/null || exit 1

ENTRYPOINT ["/opt/mailroom/scripts/entrypoint.sh"]

