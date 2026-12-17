# syntax=docker/dockerfile:1
# Northgate Books — Node.js + PostgreSQL + ops SSH in one container.
# Ordinary unprivileged `docker run`: no --privileged, no root supervisor.
# The app, PostgreSQL and sshd all run as the single bookstore user;
# root exists only as the sudo target of the misconfigured backup script.
# Stage 1: install locked npm dependencies.
FROM node:22-alpine3.21 AS deps
WORKDIR /build
COPY app/package.json app/package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts

# Stage 2: runtime with PostgreSQL, Node, OpenSSH server and sudo.
FROM node:22-alpine3.21 AS runtime
RUN apk add --no-cache postgresql16 postgresql16-contrib curl openssh-server sudo \
 && addgroup -S bookstore \
 && adduser -S -D -G bookstore -h /home/bookstore -s /bin/sh bookstore \
 && echo "bookstore:$(head -c 32 /dev/urandom | base64)" | chpasswd \
 && mkdir -p /srv/bookstore /opt/bookstore/private /opt/bookstore/scripts \
      /opt/bookstore/ssh /var/lib/bookstore/pgdata /run/bookstore \
      /home/bookstore/.ssh \
 && chown -R bookstore:bookstore /srv/bookstore /var/lib/bookstore \
      /run/bookstore /home/bookstore /opt/bookstore/ssh \
 && chmod 0700 /home/bookstore/.ssh
WORKDIR /srv/bookstore
COPY --from=deps /build/node_modules ./node_modules
COPY app/package.json ./
COPY app/server.js ./
COPY app/static ./static
COPY scripts/start.sh /opt/bookstore/scripts/start.sh
COPY scripts/backup.sh /opt/bookstore/scripts/backup.sh
COPY scripts/sshd_config /opt/bookstore/ssh/sshd_config
# Flags live in the lab-root flags/ directory and are copied in here;
# they are never hardcoded in application source.
COPY flags/web.txt /opt/bookstore/private/web.txt
COPY flags/user.txt /opt/bookstore/private/user.txt
COPY flags/root.txt /root/root.txt
RUN chmod 0755 /opt/bookstore/scripts/start.sh \
 && chown bookstore:bookstore /opt/bookstore/private/web.txt /opt/bookstore/private/user.txt \
 && chmod 0600 /opt/bookstore/private/web.txt /opt/bookstore/private/user.txt \
 && chown root:root /root/root.txt && chmod 0600 /root/root.txt \
 && chown bookstore:bookstore /opt/bookstore/scripts/backup.sh \
 && chmod 0755 /opt/bookstore/scripts/backup.sh \
 && printf 'bookstore ALL=(root) NOPASSWD: /opt/bookstore/scripts/backup.sh\n' \
      > /etc/sudoers.d/bookstore \
 && chmod 0440 /etc/sudoers.d/bookstore \
 && ssh-keygen -q -t ed25519 -N '' -f /opt/bookstore/ssh/ssh_host_ed25519_key \
 && ssh-keygen -q -t ed25519 -N '' -C ops@northgate-books \
      -f /opt/bookstore/private/ops_id_ed25519 \
 && cp /opt/bookstore/private/ops_id_ed25519.pub /home/bookstore/.ssh/authorized_keys \
 && chown bookstore:bookstore /opt/bookstore/ssh/ssh_host_ed25519_key \
      /opt/bookstore/private/ops_id_ed25519 /home/bookstore/.ssh/authorized_keys \
 && chmod 0600 /opt/bookstore/ssh/ssh_host_ed25519_key \
      /opt/bookstore/private/ops_id_ed25519 /home/bookstore/.ssh/authorized_keys \
 && node --check server.js
ENV NODE_ENV=production \
    HOME=/home/bookstore \
    PORT=8080 \
    FLAG_DIR=/opt/bookstore/private \
    PGDATA=/var/lib/bookstore/pgdata \
    PGHOST=127.0.0.1 PGPORT=5432 PGUSER=bookstore PGDATABASE=bookstore
EXPOSE 8080 2222
USER bookstore
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=5 \
  CMD curl -fsS http://127.0.0.1:8080/healthz >/dev/null || exit 1
ENTRYPOINT ["/opt/bookstore/scripts/start.sh"]
