# syntax=docker/dockerfile:1.7
FROM debian:12-slim AS sudo-build
ARG SUDO_VERSION=1.9.9
ARG SUDO_SHA256=6d6ee863a3bc26c87661093a74ec63e10fd031ceba714642d21636dfe25e3e00
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential ca-certificates curl file libpam0g-dev libssl-dev \
 && curl -fsSLo /tmp/sudo.tar.gz "https://www.sudo.ws/dist/sudo-$SUDO_VERSION.tar.gz" \
 && echo "$SUDO_SHA256  /tmp/sudo.tar.gz" | sha256sum -c - \
 && mkdir -p /tmp/sudo-src \
 && tar -xzf /tmp/sudo.tar.gz -C /tmp/sudo-src --strip-components=1 \
 && cd /tmp/sudo-src \
 && ./configure --prefix=/usr --sysconfdir=/etc --with-pam --with-tty-tickets --disable-nls \
 && make -j2 \
 && make DESTDIR=/opt/sudo install \
 && rm -rf /var/lib/apt/lists/* /tmp/sudo-src /tmp/sudo.tar.gz

FROM debian:12-slim AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates cron curl fonts-liberation \
      chromium chromium-driver \
      libaudit1 libpam0g libssl3 libzbar0 \
      mariadb-server nginx openssh-server procps supervisor vim-tiny \
      python3 python3-pip python3-venv \
 && rm -f /usr/sbin/policy-rc.d \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --system qreader \
 && useradd --system --no-create-home --home-dir /opt/qreader --shell /usr/sbin/nologin --gid qreader qreader \
 && groupadd --system runner \
 && usermod -aG runner www-data \
 && useradd --system --create-home --home-dir /app/app-testing --gid runner --shell /bin/bash runner \
 && useradd --system --create-home --home-dir /home/dev_admin --shell /bin/bash dev_admin \
 && useradd --create-home --home-dir /home/corum --shell /bin/bash corum \
 && useradd --create-home --home-dir /home/edwards --shell /bin/bash edwards \
 && mkdir -p /run/sshd /run/mysqld /var/log/supervisor /var/log/socket-agile \
      /var/lib/qreader /var/lib/qreader-web \
      /opt/qreader /opt/socket-agile/flags /opt/socket-agile/seeds \
      /app/app /app/app-testing/superpass /app/app-testing/tests/functional /app/venv \
 && chown mysql:mysql /run/mysqld /var/lib/mysql \
 && chown qreader:qreader /var/lib/qreader \
 && chown www-data:www-data /var/lib/qreader-web \
 && chown runner:runner /var/log/socket-agile \
 && printf 'corum:5db7caa1d13cc37c9fc2\nedwards:d07867c6267dcb5df0af\n' | chpasswd

COPY --from=sudo-build /opt/sudo/ /
COPY requirements.txt /tmp/requirements.txt
RUN python3 -m venv /app/venv \
 && /app/venv/bin/pip install --no-cache-dir --disable-pip-version-check -r /tmp/requirements.txt \
 && rm -f /tmp/requirements.txt

COPY app/qreader_web.py /opt/qreader/qreader_web.py
COPY app/qreader_ws.py /opt/qreader/qreader_ws.py
COPY app/templates/ /opt/qreader/templates/
COPY app/static/ /opt/qreader/static/
COPY app/superpass/ /app/app/superpass/
COPY app/superpass/ /app/app-testing/superpass/
COPY app/test_site_interactively.py /app/app-testing/tests/functional/test_site_interactively.py

COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/socket-agile.conf
COPY config/config_prod.json /app/config_prod.json
COPY config/config_test.json /app/config_test.json

COPY scripts/entrypoint.sh /usr/local/bin/socket-agile-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/socket-agile-healthcheck
COPY scripts/seed_qreader.py /opt/socket-agile/scripts/seed_qreader.py
COPY scripts/seed_superpass.py /opt/socket-agile/scripts/seed_superpass.py
COPY scripts/seed_superpass.sh /usr/local/bin/seed-superpass
COPY scripts/test_and_update.sh /app/test_and_update.sh
COPY scripts/validate_flags.py /opt/socket-agile/scripts/validate_flags.py
COPY scripts/test_qreader_browser.py /opt/socket-agile/scripts/test_qreader_browser.py

COPY seeds/qa_password.txt /opt/socket-agile/seeds/qa_password.txt
COPY seeds/test_edwards_password.txt /opt/socket-agile/seeds/test_edwards_password.txt
COPY seeds/corum_password.txt /opt/socket-agile/seeds/corum_password.txt
COPY seeds/edwards_password.txt /opt/socket-agile/seeds/edwards_password.txt
COPY seeds/test-creds.txt /app/app-testing/tests/functional/creds.txt

COPY flags/web.txt /opt/socket-agile/flags/web.txt
COPY flags/user.txt /opt/socket-agile/flags/user.txt
COPY flags/root.txt /opt/socket-agile/flags/root.txt
COPY flags/releases/1.0.0.json /opt/socket-agile/flags/1.0.0.json
COPY flags/user.txt /home/corum/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    chown -R root:root /opt/qreader /opt/socket-agile; \
    chmod -R a+rX /opt/qreader; \
    chown root:runner /app/app; \
    chmod 0775 /app/app; \
    chown -R runner:www-data /app/app/superpass; \
    find /app/app/superpass -type d -exec chmod 0755 {} \;; \
    find /app/app/superpass -type f -exec chmod 0644 {} \;; \
    chown -R root:runner /app/app-testing/superpass; \
    find /app/app-testing/superpass -type d -exec chmod 0750 {} \;; \
    find /app/app-testing/superpass -type f -exec chmod 0640 {} \;; \
    chown root:runner /app/app-testing/tests/functional/test_site_interactively.py; \
    chmod 0644 /app/app-testing/tests/functional/test_site_interactively.py; \
    chown dev_admin:runner /app/app-testing/tests/functional/creds.txt; \
    chmod 0640 /app/app-testing/tests/functional/creds.txt; \
    chown dev_admin:www-data /app/config_prod.json; \
    chmod 0640 /app/config_prod.json; \
    chown dev_admin:runner /app/config_test.json; \
    chmod 0640 /app/config_test.json; \
    chown root:runner /app/test_and_update.sh; \
    chmod 0750 /app/test_and_update.sh; \
    chown root:root /opt/socket-agile/seeds/* /opt/socket-agile/flags/*; \
    chmod 0400 /opt/socket-agile/seeds/* /opt/socket-agile/flags/*; \
    chown corum:corum /home/corum/user.txt; \
    chmod 0640 /home/corum/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown root:dev_admin /app/venv/bin/activate; \
    chmod 0664 /app/venv/bin/activate; \
    chown -R www-data:www-data /opt/qreader/templates /opt/qreader/static; \
    chown qreader:qreader /var/lib/qreader; \
    chmod 0755 /usr/local/bin/socket-agile-entrypoint /usr/local/bin/socket-agile-healthcheck /usr/local/bin/seed-superpass; \
    chmod 0755 /opt/socket-agile/scripts/seed_qreader.py /opt/socket-agile/scripts/seed_superpass.py /opt/socket-agile/scripts/validate_flags.py; \
    mkdir -p /etc/sudoers.d; \
    printf '%s\n' 'Defaults env_reset' 'Defaults env_keep += "EDITOR"' 'root ALL=(ALL:ALL) ALL' '@includedir /etc/sudoers.d' > /etc/sudoers; \
    printf '%s\n' 'edwards ALL=(dev_admin:dev_admin) NOPASSWD: sudoedit /app/config_test.json, sudoedit /app/app-testing/tests/functional/creds.txt' > /etc/sudoers.d/socket-agile; \
    chmod 0440 /etc/sudoers /etc/sudoers.d/socket-agile; \
    chmod 4755 /usr/bin/sudo; \
    printf '%s\\n' '# all users will want the env associated with this application' 'source /app/venv/bin/activate' >> /etc/bash.bashrc; \\
    printf '%s\\n' '*/1 * * * * root /bin/bash -lic true' > /etc/cron.d/socket-agile-root; \\
    printf '%s\n' '@reboot runner /bin/bash /app/test_and_update.sh' '*/1 * * * * runner /bin/bash /app/test_and_update.sh' > /etc/cron.d/socket-agile-runner; \
    chmod 0644 /etc/cron.d/socket-agile-root /etc/cron.d/socket-agile-runner; \
    printf '%s\n' '@include common-auth' '@include common-account' '@include common-session-noninteractive' > /etc/pam.d/sudo; \
    visudo -cf /etc/sudoers; \
    visudo -cf /etc/sudoers.d/socket-agile; \
    /app/venv/bin/python /opt/socket-agile/scripts/validate_flags.py; \
    /app/venv/bin/python /opt/socket-agile/scripts/seed_qreader.py; \
    chown qreader:qreader /var/lib/qreader/qreader.db; \
    chmod 0640 /var/lib/qreader/qreader.db; \
    test "$(/usr/bin/sudo -V | head -n 1)" = 'Sudo version 1.9.9'

EXPOSE 22 80 5789
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=4 CMD ["/usr/local/bin/socket-agile-healthcheck"]
ENTRYPOINT ["/usr/local/bin/socket-agile-entrypoint"]
