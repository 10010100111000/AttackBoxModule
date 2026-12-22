FROM mongo:6.0 AS ptrace-build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
COPY scripts/ptrace_any.c /tmp/ptrace_any.c
RUN mkdir -p /out/usr/local/lib && gcc -O2 -Wall -Wextra -fPIC -shared -o /out/usr/local/lib/libmailroom-ptrace.so /tmp/ptrace_any.c

FROM mongo:6.0
ENV DEBIAN_FRONTEND=noninteractive
ENV NODE_PATH=/opt/mailroom/reviewer/node_modules
RUN apt-get update && apt-get install -y --no-install-recommends apache2 libapache2-mod-php php-cli php-curl php-mbstring php-mongodb php-xml composer ca-certificates curl git openssh-server strace kpcli openssl python3 python3-venv procps iproute2 chromium nodejs npm xz-utils && rm -rf /var/lib/apt/lists/*
RUN curl -fsSLO https://dl.gitea.com/gitea/1.22.0/gitea-1.22.0-linux-amd64.xz && curl -fsSLO https://dl.gitea.com/gitea/1.22.0/gitea-1.22.0-linux-amd64.xz.sha256 && sha256sum -c gitea-1.22.0-linux-amd64.xz.sha256 && unxz gitea-1.22.0-linux-amd64.xz && install -m 0755 gitea-1.22.0-linux-amd64 /usr/local/bin/gitea && rm -f gitea-1.22.0-linux-amd64 gitea-1.22.0-linux-amd64.xz.sha256
RUN groupadd --system gitea && useradd --system --home /var/lib/gitea --shell /bin/bash --gid gitea gitea && useradd --create-home --shell /bin/bash tristan && useradd --create-home --shell /bin/bash matthew && useradd --system --create-home --shell /usr/sbin/nologin reviewbot && mkdir -p /etc/gitea /var/lib/gitea/data /var/lib/gitea/custom /var/lib/mailroom /var/www/mailroom/public /var/www/mailroom/inquiries /var/www/staffroom /var/mail /run/sshd /opt/mailroom/app /opt/mailroom/scripts /opt/mailroom/flags /opt/mailroom/reviewer && chown -R gitea:gitea /etc/gitea /var/lib/gitea && chown -R www-data:www-data /var/www/mailroom /var/www/staffroom && chmod 0755 /var/mail
COPY app/composer.json /opt/mailroom/app/composer.json
RUN composer install --working-dir=/opt/mailroom/app --no-dev --no-interaction --prefer-dist --classmap-authoritative
RUN python3 -m venv /opt/mailroom/venv && /opt/mailroom/venv/bin/pip install --no-cache-dir pykeepass==4.1.0.post1
RUN npm install --prefix /opt/mailroom/reviewer --omit=dev --no-audit --no-fund playwright-core@1.56.0 mongodb@6.6.2
COPY app/bootstrap.php /opt/mailroom/app/bootstrap.php
COPY app/staff/ /opt/mailroom/app/staff/
COPY app/public/ /var/www/mailroom/public/
COPY scripts/ /opt/mailroom/scripts/
COPY flags/user.txt flags/root.txt /opt/mailroom/flags/
COPY config/apache-vhosts.conf /etc/apache2/sites-available/mailroom.conf
COPY config/gitea-app.ini /etc/gitea/app.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY --from=ptrace-build /out/usr/local/lib/libmailroom-ptrace.so /usr/local/lib/libmailroom-ptrace.so
RUN a2enmod headers proxy proxy_http rewrite && a2dissite 000-default && a2ensite mailroom && chmod 0755 /opt/mailroom/scripts/entrypoint.sh && chown -R root:root /opt/mailroom/scripts /opt/mailroom/flags && chmod 0700 /opt/mailroom/scripts /opt/mailroom/flags && chmod 0644 /usr/local/lib/libmailroom-ptrace.so && chown root:gitea /etc/gitea/app.ini && chmod 0640 /etc/gitea/app.ini && chmod 0644 /etc/ssh/sshd_config
EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s --retries=6 CMD curl -fsS -H 'Host: mailroom.trytopwn.test' http://127.0.0.1/health.php >/dev/null || exit 1
ENTRYPOINT ["/opt/mailroom/scripts/entrypoint.sh"]
