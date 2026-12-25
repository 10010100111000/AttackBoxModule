# syntax=docker/dockerfile:1.7
FROM node:22.20.0-bookworm-slim AS deps
ENV PUPPETEER_CACHE_DIR=/opt/puppeteer-cache
WORKDIR /opt/blackout
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 make g++ pkg-config libsqlite3-dev \
 && rm -rf /var/lib/apt/lists/*
COPY package.json ./
RUN npm install --omit=dev --no-audit --no-fund \
 && npm cache clean --force

FROM node:22.20.0-bookworm-slim
ENV NODE_ENV=production \
    PORT=3000 \
    DB_PATH=/var/lib/blackout-ops/app.sqlite \
    UPLOAD_DIR=/var/lib/blackout-ops/uploads \
    FLAG_PATH=/flag.txt \
    PUPPETEER_CACHE_DIR=/opt/puppeteer-cache \
    BOT_APP_ORIGIN=http://127.0.0.1:1337

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      ca-certificates curl gnupg tini util-linux libsqlite3-0 \
      fonts-liberation libasound2 libatk-bridge2.0-0 libatk1.0-0 libatspi2.0-0 \
      libcairo2 libcups2 libdbus-1-3 libdrm2 libexpat1 libfontconfig1 libgbm1 \
      libglib2.0-0 libgtk-3-0 libnspr4 libnss3 libpango-1.0-0 libpangocairo-1.0-0 \
      libstdc++6 libx11-6 libx11-xcb1 libxcb1 libxcomposite1 libxdamage1 libxext6 \
      libxfixes3 libxkbcommon0 libxrandr2 libxrender1 libxshmfence1 libxss1 libxtst6 \
      xdg-utils libu2f-udev libvulkan1; \
    curl -fsSL https://openresty.org/package/pubkey.gpg | gpg --dearmor -o /usr/share/keyrings/openresty.gpg; \
    printf '%s\n' 'deb [signed-by=/usr/share/keyrings/openresty.gpg] https://openresty.org/package/debian bookworm openresty' > /etc/apt/sources.list.d/openresty.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends openresty=1.27.1.2-1~bookworm1; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    groupadd --system blackout-web; \
    useradd --system --create-home --home-dir /home/blackout-web --shell /usr/sbin/nologin --gid blackout-web blackout-web; \
    mkdir -p /opt/blackout /var/lib/blackout-ops/uploads /run/blackout

# Match the original challenge's outbound-network restriction. Loopback remains
# reachable so the admin browser can visit the local app and upload its proof.
ENV http_proxy=http://127.0.0.1:9999 \
    https_proxy=http://127.0.0.1:9999 \
    HTTP_PROXY=http://127.0.0.1:9999 \
    HTTPS_PROXY=http://127.0.0.1:9999 \
    no_proxy=127.0.0.1,localhost \
    NO_PROXY=127.0.0.1,localhost

COPY --from=deps /opt/blackout/node_modules /opt/blackout/node_modules
COPY --from=deps /opt/puppeteer-cache /opt/puppeteer-cache
COPY package.json app.js db.js seed.js bot.js healthcheck.js /opt/blackout/
COPY graphql/ /opt/blackout/graphql/
COPY routes/ /opt/blackout/routes/
COPY public/ /opt/blackout/public/
COPY views/ /opt/blackout/views/
COPY config/upload-guard.lua /opt/blackout/config/upload-guard.lua
COPY vendor/lua-resty-multipart-parser/ /opt/blackout/vendor/lua-resty-multipart-parser/
COPY flags/web.txt /flag.txt
COPY scripts/entrypoint.sh /usr/local/bin/blackout-entrypoint
COPY config/openresty.conf /usr/local/openresty/nginx/conf/nginx.conf

RUN set -eux; \
    chmod 0755 /usr/local/bin/blackout-entrypoint; \
    chown root:blackout-web /flag.txt; \
    chmod 0440 /flag.txt; \
    chown -R root:blackout-web /opt/puppeteer-cache; \
    chmod -R g+rX /opt/puppeteer-cache; \
    node --check /opt/blackout/app.js; \
    node --check /opt/blackout/db.js; \
    node --check /opt/blackout/seed.js; \
    node --check /opt/blackout/bot.js; \
    node --check /opt/blackout/healthcheck.js; \
    node --check /opt/blackout/graphql/schema.js; \
    node --check /opt/blackout/graphql/resolvers.js; \
    node --check /opt/blackout/routes/pages.js; \
    runuser -u blackout-web -- env HOME=/home/blackout-web PATH=/usr/local/bin:/usr/bin:/bin PUPPETEER_CACHE_DIR=/opt/puppeteer-cache http_proxy=http://127.0.0.1:9999 https_proxy=http://127.0.0.1:9999 HTTP_PROXY=http://127.0.0.1:9999 HTTPS_PROXY=http://127.0.0.1:9999 no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost sh -c 'cd /opt/blackout && /usr/local/bin/node -e "const fs=require(\"fs\"); const p=require(\"puppeteer\"); if(!fs.existsSync(p.executablePath())) throw new Error(\"Puppeteer browser binary missing\"); (async()=>{const browser=await p.launch({headless:true,args:[\"--no-sandbox\",\"--disable-dev-shm-usage\",\"--disable-background-networking\",\"--no-first-run\",\"--no-default-browser-check\",\"--proxy-server=http://127.0.0.1:9999\",\"--proxy-bypass-list=127.0.0.1;localhost\"]}); await browser.close();})().catch(error=>{console.error(error);process.exit(1);});"'; \
    openresty -t

WORKDIR /opt/blackout
EXPOSE 1337
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["node", "/opt/blackout/healthcheck.js"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/blackout-entrypoint"]
