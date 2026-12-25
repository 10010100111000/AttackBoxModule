FROM ubuntu:jammy-20261214.1@sha256:a0b716734eb8e9685ff19798fd8a66c14d38b58ecc58a297e15adf5e10af012d
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC
ARG UBUNTU_SNAPSHOT=20261225T093200Z
COPY apt-packages.lock /tmp/apt-packages.lock
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list.d/*.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" > /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy-updates main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://archive.ubuntu.com/ubuntu jammy-backports main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    printf 'deb [snapshot=%s] http://security.ubuntu.com/ubuntu jammy-security main restricted universe multiverse\n' "$UBUNTU_SNAPSHOT" >> /etc/apt/sources.list; \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.4.11; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; \
    chmod 0755 /usr/sbin/policy-rc.d; \
    apt-get update -o Acquire::https::Verify-Peer=false; \
    apt-get install -o Acquire::https::Verify-Peer=false -y --no-install-recommends ca-certificates=20261130ubuntu0.22.04.1; \
    apt-get update; \
    xargs -r apt-get install -y --no-install-recommends < /tmp/apt-packages.lock; \
    while IFS='=' read -r package expected; do \
      actual="$(dpkg-query -W -f='${Version}' "$package")"; \
      if [ "$actual" != "$expected" ]; then \
        printf 'Package version mismatch: %s expected %s got %s\n' "$package" "$expected" "$actual" >&2; \
        exit 1; \
      fi; \
    done < /tmp/apt-packages.lock; \
    rm -f /tmp/apt-packages.lock; \
    rm -f /usr/sbin/policy-rc.d; \
    rm -f /etc/ssh/ssh_host_*; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*
COPY app/ /var/www/html/
COPY config/ /opt/reset/config/
COPY scripts/ /opt/reset/scripts/
COPY flags/web.txt /opt/reset/web-flag.txt
COPY flags/user.txt /opt/reset/seed/user.txt
COPY flags/root.txt /opt/reset/seed/root.txt
COPY secrets/sadm-password /root/.sadm-password
RUN chmod 0755 /opt/reset/scripts/*.sh && \
    chmod 0600 /root/.sadm-password && \
    /opt/reset/scripts/build-setup.sh && \
    php -l /var/www/html/index.php && \
    php -l /var/www/html/reset_password.php && \
    php -l /var/www/html/dashboard.php && \
    php -l /var/www/html/private_34eee5d2/db.php && \
    php -l /opt/reset/scripts/init_db.php
EXPOSE 22 80 512 513 514
HEALTHCHECK --interval=20s --timeout=8s --start-period=45s --retries=5 CMD ["/opt/reset/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/opt/reset/scripts/entrypoint.sh"]
