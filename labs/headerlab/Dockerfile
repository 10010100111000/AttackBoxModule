# syntax=docker/dockerfile:1.7
FROM node:26.14.0-bookworm-slim AS deps
WORKDIR /opt/headerlab
COPY package.json ./
RUN npm install --omit=dev --no-audit --no-fund && npm cache clean --force

FROM node:26.14.0-bookworm-slim AS runtime
ENV NODE_ENV=production \
    PORT=3000 \
    DB_PATH=/var/lib/headerlab/headerlab.sqlite \
    SESSION_SECRET=headerlab-local-training-session-secret

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends nginx supervisor curl ca-certificates; \
    rm -rf /var/lib/apt/lists/*; \
    groupadd --system headerlab; \
    useradd --system --gid headerlab --home-dir /opt/headerlab --no-create-home --shell /usr/sbin/nologin headerlab; \
    install -d -o headerlab -g headerlab -m 0750 /var/lib/headerlab /var/log/headerlab; \
    install -d -o www-data -g www-data -m 0750 /var/cache/nginx/headerlab; \
    rm -f /etc/nginx/sites-enabled/default

WORKDIR /opt/headerlab
COPY --from=deps /opt/headerlab/node_modules ./node_modules
COPY package.json db.js seed.js server.js healthcheck.js ./
COPY flags/ ./flags/
COPY views/ ./views/
COPY public/ ./public/
COPY tests/ ./tests/
COPY config/nginx.conf /etc/nginx/conf.d/default.conf
COPY config/supervisord.conf /etc/supervisor/conf.d/headerlab.conf
COPY scripts/entrypoint.sh /usr/local/bin/headerlab-entrypoint

RUN set -eux; \
    chown -R root:headerlab /opt/headerlab; \
    find /opt/headerlab -type d -exec chmod 0750 {} \;; \
    find /opt/headerlab -type f -exec chmod 0640 {} \;; \
    chmod 0750 /usr/local/bin/headerlab-entrypoint; \
    node --check /opt/headerlab/server.js; \
    node --check /opt/headerlab/seed.js; \
    nginx -t

EXPOSE 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=30s --retries=5 CMD node /opt/headerlab/healthcheck.js
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/local/bin/headerlab-entrypoint"]
