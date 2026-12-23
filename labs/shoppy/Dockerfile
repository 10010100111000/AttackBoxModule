FROM nginx:1.23.1@sha256:2f770d2fe27bc85f68fd7fe6a63900ef7076bc703022fe81b980377fe3d27b70

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC

RUN set -eux; \
  rm -f /etc/apt/sources.list /etc/apt/sources.list.d/debian.sources; \
  printf '%s\n' \
    'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261223T000000Z bullseye main' \
    'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261223T000000Z bullseye-updates main' \
    'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20261223T000000Z bullseye-security main' \
    > /etc/apt/sources.list; \
  echo 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99snapshot; \
  apt-get update; \
  apt-get install -y --no-install-recommends bash ca-certificates curl dirmngr gnupg passwd procps tar util-linux xz-utils; \
  apt-get clean; \
  rm -rf /var/lib/apt/lists/*

RUN set -eux; \
  curl -fsSL https://pgp.mongodb.com/server-5.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-5.0.gpg; \
  echo "deb [ arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-5.0.gpg ] https://repo.mongodb.org/apt/debian buster/mongodb-org/5.0 main" \
    > /etc/apt/sources.list.d/mongodb-org-5.0.list; \
  apt-get update; \
  apt-get install -y --no-install-recommends mongodb-org-server=5.0.12; \
  mongod --version | grep -F "db version v5.0.12"; \
  apt-get clean; \
  rm -rf /var/lib/apt/lists/*

RUN set -eux; \
  NODE_VERSION=18.6.0; \
  curl -fsSL "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz; \
  printf '%s  %s\n' "6a33e0ad02c9a3ce0ab298bba95055d45df05dfe0810e871ab5087d9f7852017" /tmp/node.tar.xz | sha256sum -c -; \
  tar -xJf /tmp/node.tar.xz --strip-components=1 -C /usr/local; \
  node --version | grep -Fx "v${NODE_VERSION}"; \
  npm --version | grep -Fx "8.13.2"; \
  rm -f /tmp/node.tar.xz

RUN useradd -m -s /bin/bash jaeger \
  && mkdir -p /var/lib/mongodb /var/log/mongodb /var/lib/shoppy/exports \
      /home/jaeger/ShoppyApp/app/models /home/jaeger/ShoppyApp/public \
      /home/jaeger/ShoppyApp/scripts /opt/shoppy/flags/releases \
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
COPY config/nginx.conf /etc/nginx/conf.d/default.conf
COPY flags/ /opt/shoppy/flags/
COPY scripts/entrypoint.sh /usr/local/sbin/shoppy-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/shoppy-healthcheck

RUN chmod 700 /opt/shoppy/flags /opt/shoppy/flags/releases \
  && chmod 600 /opt/shoppy/flags/manifest.json /opt/shoppy/flags/releases/1.0.0.json \
  && chown -R jaeger:jaeger /home/jaeger/ShoppyApp \
  && chown jaeger:jaeger /var/lib/shoppy/exports \
  && chmod 700 /var/lib/shoppy/exports \
  && chmod 750 /usr/local/sbin/shoppy-entrypoint /usr/local/sbin/shoppy-healthcheck \
  && nginx -t \
  && nginx -v 2>&1 | grep -F "nginx/1.23.1"

EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=6 CMD /usr/local/sbin/shoppy-healthcheck
ENTRYPOINT ["/usr/local/sbin/shoppy-entrypoint"]
