# syntax=docker/dockerfile:1.7
FROM ghost:5.58@sha256:0cb5c22842155049db63ef38a755a0454d313f6e318a55a01097ac44da55299c AS ghost-runtime

FROM ubuntu:22.04 AS target
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8

RUN set -eux; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod 0755 /usr/sbin/policy-rc.d; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      apache2 mysql-server openssh-server sudo supervisor git curl ca-certificates \
      python3 python3-pip iproute2 libvips42 libstdc++6 libgcc-s1 libatomic1 netcat-openbsd; \
    rm -f /usr/sbin/policy-rc.d; \
    rm -rf /var/lib/apt/lists/*; \
    a2enmod proxy proxy_http headers rewrite; \
    install -d -m 0755 /run/sshd /run/mysqld /var/log/supervisor \
      /opt/linkvortex/scripts /opt/linkvortex/config /opt/linkvortex/flags \
      /opt/ghost /var/quarantined /var/www/dev.linkvortex.ttp; \
    groupadd --gid 1000 node; \
    useradd --uid 1000 --gid 1000 --home-dir /home/node --create-home --shell /usr/sbin/nologin node; \
    useradd --create-home --home-dir /home/bob --shell /bin/bash bob

COPY --from=ghost-runtime /usr/local/bin/node /usr/local/bin/node
COPY --from=ghost-runtime --chown=1000:1000 /var/lib/ghost /var/lib/ghost

COPY config/apache-linkvortex.conf /etc/apache2/sites-available/000-default.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/ghost-seed.production.json /opt/linkvortex/config/ghost-seed.production.json
COPY config/ghost-runtime.production.json /opt/linkvortex/config/ghost-runtime.production.json
COPY config/ghost-source.production.json /opt/linkvortex/config/ghost-source.production.json
COPY web/dev-index.html /var/www/dev.linkvortex.ttp/index.html
COPY scripts/ /opt/linkvortex/scripts/
COPY flags/ /opt/linkvortex/flags/

RUN set -eux; \
    chmod 0755 /opt/linkvortex/scripts/*.sh; \
    chmod 0644 /opt/linkvortex/config/*.json; \
    chown -R root:root /opt/linkvortex; \
    chown -R node:node /var/lib/ghost; \
    install -d -o root -g root -m 0755 /var/quarantined; \
    install -o root -g root -m 0755 /opt/linkvortex/scripts/clean_symlink.sh /opt/ghost/clean_symlink.sh; \
    printf 'Defaults:bob env_keep += "CHECK_CONTENT"\nbob ALL=(ALL) NOPASSWD: /usr/bin/bash /opt/ghost/clean_symlink.sh *.png\n' > /etc/sudoers.d/linkvortex-bob; \
    chmod 0440 /etc/sudoers.d/linkvortex-bob; \
    visudo -cf /etc/sudoers.d/linkvortex-bob; \
    /opt/linkvortex/scripts/prepare-dev-repo.sh

EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=8s --start-period=120s --retries=6 CMD ["/opt/linkvortex/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/linkvortex/scripts/entrypoint.sh"]
