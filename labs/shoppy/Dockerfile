FROM debian:bookworm-slim@sha256:89752e4ca018819124905ecbc6990f385c0e2aab3b7cf7ccb104d7ad3fc5ab5b

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

COPY apt-packages.lock /tmp/apt-packages.lock

RUN set -eux; \
  rm -f /etc/apt/sources.list /etc/apt/sources.list.d/debian.sources; \
  printf '%s\n' \
    'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20261223T000000Z bookworm main' \
    'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20261223T000000Z bookworm-updates main' \
    'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian-security/20261223T000000Z bookworm-security main' \
    > /etc/apt/sources.list; \
  echo 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot; \
  apt-get update; \
  xargs apt-get install -y --no-install-recommends < /tmp/apt-packages.lock; \
  apt-get clean; \
  find /var/lib/apt/lists -mindepth 1 -maxdepth 1 -type f -delete; \
  rm -f /tmp/apt-packages.lock

RUN curl -fsSL https://pgp.mongodb.com/server-8.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-8.0.gpg \
  && echo "deb [ arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-8.0.gpg ] https://repo.mongodb.org/apt/debian bookworm/mongodb-org/8.0 main" > /etc/apt/sources.list.d/mongodb-org-8.0.list \
  && apt-get update \
  && apt-get install -y --no-install-recommends mongodb-org-server=8.0.40 \
  && mongod --version | grep -F "db version v8.0.40" \
  && apt-get clean \
  && find /var/lib/apt/lists -mindepth 1 -maxdepth 1 -type f -delete

RUN set -eux; \
  NODE_VERSION=20.18.1; \
  curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz; \
  printf '%s  %s\n' "c6fa75c841cbffac851678a472f2a5bd612fff8308ef39236190e1f8dbb0e567" /tmp/node.tar.xz | sha256sum -c -; \
  tar -xJf /tmp/node.tar.xz --strip-components=1 -C /usr/local; \
  node --version | grep -Fx "v${NODE_VERSION}"; \
  npm --version | grep -Fx "10.8.2"; \
  rm -f /tmp/node.tar.xz

RUN useradd -m -s /bin/bash jaeger \
  && mkdir -p /var/lib/mongodb /var/log/mongodb /var/lib/shoppy/exports /home/jaeger/ShoppyApp/app /home/jaeger/ShoppyApp/public /home/jaeger/ShoppyApp/scripts /opt/shoppy/flags/releases \
  && chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb \
  && chown -R jaeger:jaeger /var/lib/shoppy

WORKDIR /home/jaeger/ShoppyApp/app
COPY app/package.json /home/jaeger/ShoppyApp/app/package.json
COPY app/package-lock.json /home/jaeger/ShoppyApp/app/package-lock.json
RUN npm ci --omit=dev --no-audit --no-fund \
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
  && chmod 600 /opt/shoppy/flags/manifest.json /opt/shoppy/flags/releases/1.0.0.json \
  && chown -R jaeger:jaeger /home/jaeger/ShoppyApp \
  && touch /var/log/shoppy-app.log \
  && chown jaeger:jaeger /var/log/shoppy-app.log \
  && chmod 750 /usr/local/sbin/shoppy-entrypoint /usr/local/sbin/shoppy-healthcheck \
  && nginx -t \
  && nginx -v 2>&1 | grep -F "nginx/1.22.1"

EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=6 CMD /usr/local/sbin/shoppy-healthcheck
ENTRYPOINT ["/usr/local/sbin/shoppy-entrypoint"]
