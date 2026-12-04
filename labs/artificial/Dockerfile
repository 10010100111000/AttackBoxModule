# syntax=docker/dockerfile:1.7
FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV TF_CPP_MIN_LOG_LEVEL=3

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl bzip2 tar gzip \
      python3.8 python3-pip python3.8-distutils \
      nginx openssh-server supervisor sqlite3 procps iproute2 \
      libgomp1 libstdc++6 \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN python3.8 -m pip install --no-cache-dir --upgrade "pip==24.3.1" \
 && python3.8 -m pip install --no-cache-dir -r /tmp/requirements.txt \
 && rm -f /tmp/requirements.txt

# Pin the exact Backrest and Restic releases used by the original machine.
RUN set -eux; \
    mkdir -p /tmp/backrest /opt/backrest; \
    curl -fsSL https://github.com/garethgeorge/backrest/releases/download/v1.7.2/backrest_Linux_x86_64.tar.gz -o /tmp/backrest_Linux_x86_64.tar.gz; \
    curl -fsSL https://github.com/garethgeorge/backrest/releases/download/v1.7.2/backrest_1.7.2_checksums.txt -o /tmp/backrest-checksums.txt; \
    grep -F 'backrest_Linux_x86_64.tar.gz' /tmp/backrest-checksums.txt | (cd /tmp && sha256sum -c -); \
    tar -xzf /tmp/backrest_Linux_x86_64.tar.gz -C /tmp/backrest; \
    backrest_bin="$(find /tmp/backrest -type f -name backrest | head -n 1)"; \
    test -n "$backrest_bin"; \
    install -m 0755 "$backrest_bin" /opt/backrest/backrest; \
    install_script="$(find /tmp/backrest -type f -name install.sh | head -n 1)"; \
    if [ -n "$install_script" ]; then install -m 0755 "$install_script" /opt/backrest/install.sh; fi; \
    curl -fsSL https://github.com/restic/restic/releases/download/v0.17.3/restic_0.17.3_linux_amd64.bz2 -o /tmp/restic_0.17.3_linux_amd64.bz2; \
    curl -fsSL https://github.com/restic/restic/releases/download/v0.17.3/SHA256SUMS -o /tmp/restic-SHA256SUMS; \
    grep -F 'restic_0.17.3_linux_amd64.bz2' /tmp/restic-SHA256SUMS | (cd /tmp && sha256sum -c -); \
    bunzip2 -c /tmp/restic_0.17.3_linux_amd64.bz2 > /opt/backrest/restic; \
    chmod 0755 /opt/backrest/restic; \
    /opt/backrest/restic version | grep -F 'restic 0.17.3'; \
    rm -rf /tmp/backrest /tmp/backrest_Linux_x86_64.tar.gz /tmp/backrest-checksums.txt /tmp/restic_0.17.3_linux_amd64.bz2 /tmp/restic-SHA256SUMS

RUN groupadd --gid 1000 gael \
 && groupadd --gid 1001 app \
 && groupadd --gid 1007 sysadm \
 && useradd --uid 1000 --gid 1000 --groups sysadm --create-home --home-dir /home/gael --shell /bin/bash gael \
 && useradd --uid 1001 --gid 1001 --create-home --home-dir /home/app --shell /bin/bash app \
 && echo 'gael:mattp005numbertwo' | chpasswd

WORKDIR /home/app/app
COPY app/ /home/app/app/
COPY flags/user.txt /home/gael/user.txt
COPY flags/root.txt /root/root.txt
COPY flags/backrest_jwt_secret.txt /opt/backrest/jwt-secret

COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/artificial.conf
COPY config/backrest.json /opt/backrest/.config/backrest/config.json
COPY config/root-scripts-config.json /root/scripts/config.json
COPY scripts/root-cleanup.sh /root/scripts/cleanup.sh
COPY scripts/entrypoint.sh /usr/local/bin/artificial-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/artificial-healthcheck

RUN set -eux; \
    mkdir -p /run/sshd /var/backups /home/app/app/instance /home/app/app/models /opt/backrest/processlogs /root/scripts; \
    chmod 0600 /opt/backrest/.config/backrest/config.json /opt/backrest/jwt-secret; \
    chown -R app:app /home/app/app; \
    chmod 0750 /home/app /home/app/app /home/app/app/instance /home/app/app/models; \
    chown gael:gael /home/gael/user.txt; chmod 0640 /home/gael/user.txt; \
    chmod 0750 /home/gael; \
    chown root:root /root/root.txt /root/scripts/config.json /root/scripts/cleanup.sh; \
    chmod 0600 /root/root.txt /root/scripts/config.json; \
    chmod 0700 /root/scripts /root/scripts/cleanup.sh; \
    chmod 0755 /opt/backrest/backrest /opt/backrest/restic; \
    chown root:app /etc/supervisor/conf.d/artificial.conf; \
    chmod 0640 /etc/supervisor/conf.d/artificial.conf; \
    rm -f /etc/nginx/sites-enabled/default; \
    ln -s /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default; \
    chmod 0755 /usr/local/bin/artificial-entrypoint /usr/local/bin/artificial-healthcheck; \
    chmod 0644 /etc/ssh/sshd_config /etc/nginx/sites-available/default

# Seed a valid model-review account in the existing SQLite user table and link
# it to a real model record in the existing model table. The Flag is mounted
# only for this instruction and is not copied into an image layer.
RUN --mount=type=bind,source=flags/database.txt,target=/run/secrets/database_flag,ro \
    runuser -u app -- python3.8 /home/app/app/seed_db.py --database-flag-file /run/secrets/database_flag

# Bootstrap Backrest's real data directory so its operation log and other
# state exist before the archive is created. It consumes the same 64-byte
# JWT signing key that is later exposed through the sysadm-readable archive.
RUN set -eux; \
    HOME=/root BACKREST_PORT=127.0.0.1:19898 BACKREST_CONFIG=/opt/backrest/.config/backrest/config.json BACKREST_DATA=/opt/backrest BACKREST_RESTIC_COMMAND=/opt/backrest/restic /opt/backrest/backrest >/tmp/backrest-bootstrap.log 2>&1 & \
    backrest_pid=$!; \
    ready=0; \
    for attempt in $(seq 1 40); do \
      if timeout 2 bash -c ":</dev/tcp/127.0.0.1/19898" 2>/dev/null; then ready=1; break; fi; \
      if ! kill -0 "$backrest_pid" 2>/dev/null; then cat /tmp/backrest-bootstrap.log; exit 1; fi; \
      sleep 1; \
    done; \
    test "$ready" = 1; \
    sleep 2; \
    kill "$backrest_pid"; \
    wait "$backrest_pid" || true; \
    chmod 0600 /opt/backrest/jwt-secret; \
    rm -f /tmp/backrest-bootstrap.log; \
    tar -cf /var/backups/backrest_backup.tar.gz -C /opt backrest; \
    chown root:sysadm /var/backups/backrest_backup.tar.gz; \
    chmod 0640 /var/backups/backrest_backup.tar.gz

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=10s --start-period=90s --retries=6 CMD ["/usr/local/bin/artificial-healthcheck"]
ENTRYPOINT ["/usr/local/bin/artificial-entrypoint"]
