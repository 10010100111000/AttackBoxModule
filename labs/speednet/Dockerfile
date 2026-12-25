# syntax=docker/dockerfile:1.7
# The original HTTP response identifies Nginx 1.28.0. Express is reconstructed behind it.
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

FROM nginx:1.28.0-bookworm AS runtime
ENV NODE_ENV=production \
    SPEEDNET_PORT=8080 \
    SPEEDNET_PUBLIC_PORT=80 \
    SPEEDNET_DB_PATH=/data/speednet.sqlite \
    SPEEDNET_JWT_SECRET_FILE=/data/jwt-secret \
    SPEEDNET_FLAG_FILE=/opt/speednet/seeds/web.txt
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends libstdc++6 libatomic1 ca-certificates; \
    rm -rf /var/lib/apt/lists/*; \
    groupadd --system --gid 10001 speednet; \
    useradd --system --uid 10001 --gid speednet --create-home \
      --home-dir /home/speednet --shell /usr/sbin/nologin speednet; \
    mkdir -p /opt/speednet /opt/speednet/seeds /data; \
    chown speednet:speednet /data; \
    rm -f /etc/nginx/conf.d/default.conf
WORKDIR /opt/speednet
COPY --from=build /usr/local/bin/node /usr/local/bin/node
COPY --from=build /opt/speednet/node_modules ./node_modules
COPY --from=build /opt/speednet/dist ./dist
COPY package.json ./package.json
COPY server ./server
COPY flags/web.txt ./seeds/web.txt
COPY nginx.conf /etc/nginx/conf.d/speednet.conf
RUN set -eux; \
    chown -R root:speednet /opt/speednet; \
    chmod -R a+rX /opt/speednet; \
    chmod 0440 /opt/speednet/seeds/web.txt; \
    nginx -t; \
    node --version; \
    if grep -R -F "$(cat /opt/speednet/seeds/web.txt)" /opt/speednet/dist; then \
      echo "Web Flag must not be present in public frontend assets" >&2; exit 1; \
    fi
EXPOSE 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=20s --retries=4 \
  CMD ["node", "/opt/speednet/server/healthcheck.js"]
ENTRYPOINT ["node", "server/entrypoint.js"]
