# syntax=docker/dockerfile:1.7

FROM node:26.15.1-bookworm-slim AS build
ENV NODE_ENV=development
WORKDIR /opt/speednet
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 make g++ \
    && rm -rf /var/lib/apt/lists/*
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY index.html vite.config.ts tsconfig.json ./
COPY src/client ./src/client
RUN npm run build \
    && npm prune --omit=dev --no-audit --no-fund \
    && npm cache clean --force

FROM node:26.15.1-bookworm-slim AS runtime
ENV NODE_ENV=production \
    SPEEDNET_PORT=8080 \
    SPEEDNET_DB_PATH=/data/speednet.sqlite \
    SPEEDNET_JWT_SECRET_FILE=/data/jwt-secret \
    SPEEDNET_FLAG_FILE=/opt/speednet/seeds/web.txt
RUN set -eux; \
    groupadd --system --gid 10001 speednet; \
    useradd --system --uid 10001 --gid speednet --create-home \
      --home-dir /home/speednet --shell /usr/sbin/nologin speednet; \
    mkdir -p /opt/speednet /opt/speednet/seeds /data; \
    chown speednet:speednet /data
WORKDIR /opt/speednet
COPY --from=build /opt/speednet/node_modules ./node_modules
COPY --from=build /opt/speednet/dist ./dist
COPY package.json ./package.json
COPY server ./server
COPY flags/web.txt ./seeds/web.txt
RUN set -eux; \
    chown -R root:speednet /opt/speednet; \
    chmod -R a+rX /opt/speednet; \
    chmod 0440 /opt/speednet/seeds/web.txt; \
    if grep -R -F "$(cat /opt/speednet/seeds/web.txt)" /opt/speednet/dist; then \
      echo "Web Flag must not be present in public frontend assets" >&2; exit 1; \
    fi
USER speednet
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=5s --start-period=20s --retries=4 \
  CMD ["node", "/opt/speednet/server/healthcheck.js"]
CMD ["node", "server/index.js"]
