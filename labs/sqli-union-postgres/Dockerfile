# syntax=docker/dockerfile:1
# 山外书房 — Node.js + PostgreSQL in one unprivileged container.
# Stage 1: install locked npm dependencies.
FROM node:22-alpine3.21 AS deps
WORKDIR /build
COPY app/package.json app/package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts

# Stage 2: runtime with PostgreSQL server + Node, single non-root user.
FROM node:22-alpine3.21 AS runtime
RUN apk add --no-cache postgresql16 postgresql16-contrib curl \
 && addgroup -S bookstore && adduser -S -D -G bookstore -h /home/bookstore bookstore \
 && mkdir -p /srv/bookstore /opt/bookstore/private /opt/bookstore/scripts \
      /var/lib/bookstore/pgdata /run/bookstore /home/bookstore \
 && chown -R bookstore:bookstore /srv/bookstore /var/lib/bookstore /run/bookstore /home/bookstore
WORKDIR /srv/bookstore
COPY --from=deps /build/node_modules ./node_modules
COPY app/package.json ./
COPY app/server.js ./
COPY app/static ./static
COPY scripts/start.sh /opt/bookstore/scripts/start.sh
# Flags live in the lab-root flags/ directory and are copied in here;
# they are never hardcoded in application source.
COPY flags/web.txt /opt/bookstore/private/web.txt
COPY flags/admin.txt /opt/bookstore/private/admin.txt
RUN chmod 0755 /opt/bookstore/scripts/start.sh \
 && chown bookstore:bookstore /opt/bookstore/private/web.txt /opt/bookstore/private/admin.txt \
 && chmod 0600 /opt/bookstore/private/web.txt /opt/bookstore/private/admin.txt \
 && node --check server.js
ENV NODE_ENV=production \
    HOME=/home/bookstore \
    PORT=8080 \
    FLAG_DIR=/opt/bookstore/private \
    PGDATA=/var/lib/bookstore/pgdata \
    PGHOST=127.0.0.1 PGPORT=5432 PGUSER=bookstore PGDATABASE=bookstore
EXPOSE 8080
USER bookstore
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=5 \
  CMD curl -fsS http://127.0.0.1:8080/healthz >/dev/null || exit 1
ENTRYPOINT ["/opt/bookstore/scripts/start.sh"]
