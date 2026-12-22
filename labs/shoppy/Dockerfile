FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gnupg \
    nginx \
    procps \
    xz-utils \
  && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://pgp.mongodb.com/server-8.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-8.0.gpg \
  && echo "deb [ arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-8.0.gpg ] https://repo.mongodb.org/apt/debian bookworm/mongodb-org/8.0 main" > /etc/apt/sources.list.d/mongodb-org-8.0.list \
  && apt-get update \
  && apt-get install -y --no-install-recommends mongodb-org-server \
  && mongod --version \
  && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
  NODE_VERSION=20.18.1; \
  curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/SHASUMS256.txt" -o /tmp/SHASUMS256.txt; \
  curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz; \
  EXPECTED_SHA=$(grep " node-v${NODE_VERSION}-linux-x64.tar.xz$" /tmp/SHASUMS256.txt | awk '{ print $1 }'); \
  test -n "$EXPECTED_SHA"; \
  printf '%s  %s\n' "$EXPECTED_SHA" /tmp/node.tar.xz | sha256sum -c -; \
  tar -xJf /tmp/node.tar.xz --strip-components=1 -C /usr/local; \
  node --version | grep -Fx "v${NODE_VERSION}"; \
  rm -f /tmp/SHASUMS256.txt /tmp/node.tar.xz

RUN useradd -m -s /bin/bash jaeger \
  && mkdir -p /var/lib/mongodb /var/log/mongodb /home/jaeger/ShoppyApp/app /home/jaeger/ShoppyApp/public /home/jaeger/ShoppyApp/scripts /opt/shoppy/flags/releases \
  && chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb

WORKDIR /home/jaeger/ShoppyApp/app
COPY app/package.json /home/jaeger/ShoppyApp/app/package.json
RUN npm install --omit=dev --no-audit --no-fund \
  && node --version \
  && npm --version \
  && npm cache clean --force

COPY app/ /home/jaeger/ShoppyApp/app/
COPY public/ /home/jaeger/ShoppyApp/public/
COPY scripts/seed.js /home/jaeger/ShoppyApp/scripts/seed.js
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY flags/ /opt/shoppy/flags/
COPY scripts/entrypoint.sh /usr/local/sbin/shoppy-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/shoppy-healthcheck

RUN chmod 700 /opt/shoppy/flags /opt/shoppy/flags/releases \
  && chmod 600 /opt/shoppy/flags/manifest.json /opt/shoppy/flags/web.txt /opt/shoppy/flags/releases/1.0.0.json \
  && chown -R jaeger:jaeger /home/jaeger/ShoppyApp \
  && touch /var/log/shoppy-app.log \
  && chown jaeger:jaeger /var/log/shoppy-app.log \
  && chmod 750 /usr/local/sbin/shoppy-entrypoint /usr/local/sbin/shoppy-healthcheck \
  && nginx -t

EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=6 CMD /usr/local/sbin/shoppy-healthcheck
ENTRYPOINT ["/usr/local/sbin/shoppy-entrypoint"]
