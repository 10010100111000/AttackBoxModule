# syntax=docker/dockerfile:1.7

FROM debian:bookworm-slim AS mongo-package
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl gnupg; \
    curl -fsSL https://pgp.mongodb.com/server-8.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-8.0.gpg; \
    echo 'deb [arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-8.0.gpg] https://repo.mongodb.org/apt/debian bookworm/mongodb-org/8.0 main' > /etc/apt/sources.list.d/mongodb-org-8.0.list; \
    apt-get update; \
    cd /tmp; \
    apt-get download mongodb-org-server=8.0.4; \
    dpkg-deb -x mongodb-org-server_8.0.4_amd64.deb /mongodb; \
    test -x /mongodb/usr/bin/mongod

FROM ubuntu:20.04 AS ffmpeg-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
      ca-certificates curl build-essential yasm nasm pkg-config gnupg xz-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp
RUN set -eux; \
    curl -fsSLO https://ffmpeg.org/releases/ffmpeg-2.8.4.tar.xz; \
    curl -fsSLO https://ffmpeg.org/releases/ffmpeg-2.8.4.tar.xz.asc; \
    curl -fsSL https://ffmpeg.org/ffmpeg-devel.asc -o ffmpeg-devel.asc; \
    gpg --batch --import ffmpeg-devel.asc; \
    fingerprint="$(gpg --batch --with-colons --fingerprint ffmpeg-devel@ffmpeg.org | awk -F: '$1 == "fpr" { print $10; exit }')"; \
    test "$fingerprint" = "FCF986EA15E6E293A5644F10B4322F04D67658D8"; \
    gpg --batch --verify ffmpeg-2.8.4.tar.xz.asc ffmpeg-2.8.4.tar.xz; \
    tar -xJf ffmpeg-2.8.4.tar.xz; \
    mv ffmpeg-2.8.4 ffmpeg; \
    cd /tmp/ffmpeg; \
    ! grep -q 'only http(s) & file are allowed' libavformat/hls.c; \
    ./configure \
       --prefix=/opt/ffmpeg \
       --disable-shared \
       --enable-static \
       --disable-doc \
       --disable-ffplay \
       --disable-ffprobe \
       --disable-ffserver \
       --disable-debug \
    && make -j2 \
    && make install \
    && /opt/ffmpeg/bin/ffmpeg -version | grep -F 'ffmpeg version 2.8.4'

FROM gcc:12-bookworm AS nreport-build
WORKDIR /src
COPY nreport/nreport.c ./nreport.c
RUN mkdir -p /out \
    && gcc -O0 -g -fno-pie -no-pie -fstack-protector-all \
       -Wl,-z,relro,-z,noexecstack -o /out/nreport ./nreport.c \
    && nm -an /out/nreport | grep -E ' [Bb] state$'

FROM node:26.14.0-bookworm-slim AS node-deps
WORKDIR /opt/overgraph
COPY package.json ./
RUN npm install --omit=dev --no-audit --no-fund \
    && npm cache clean --force

FROM node:26.14.0-bookworm-slim AS runtime
ENV NODE_ENV=production \
    OVERGRAPH_MONGO_URL=mongodb://127.0.0.1:27017/overgraph \
    OVERGRAPH_PORT=8080 \
    CHROMIUM_PATH=/usr/bin/chromium

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      ca-certificates=20250419~deb12u2 curl=7.88.1-10+deb12u15 \
      openssl=3.0.22-1~deb12u2 tini=0.19.0-1+b3 procps=2:4.0.2-3 util-linux \
      nginx=1.22.1-9+deb12u12 openssh-server=1:9.2p1-2+deb12u10 \
      socat=1.7.4.4-2 chromium=156.0.8078.129-1~deb12u1 \
      libcurl4=7.88.1-10+deb12u15 libgssapi-krb5-2=1.20.1-2+deb12u5 \
      liblzma5=5.4.1-1+deb12u2 libssl3=3.0.22-1~deb12u2 \
      libldap-2.5-0=2.5.13+dfsg-5 libsasl2-2=2.1.28+dfsg-10+deb12u1 \
      libsnappy1v5=1.1.9-3 libzstd1=1.5.4+dfsg2-5+deb12u1 \
      libstdc++6=12.2.0-14+deb12u1; \
    rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    groupadd --system overgraph-web; \
    groupadd --system overgraph-bot; \
    useradd --system --create-home --home-dir /home/overgraph-web \
      --shell /usr/sbin/nologin --gid overgraph-web overgraph-web; \
    useradd --system --create-home --home-dir /home/overgraph-bot \
      --shell /usr/sbin/nologin --gid overgraph-bot overgraph-bot; \
    useradd --uid 1001 --create-home --home-dir /home/user \
      --shell /bin/bash user; \
    mkdir -p /opt/overgraph /opt/overgraph/seeds /opt/overgraph/bot-seeds \
      /usr/local/bin/Nreport /var/lib/overgraph/mongo \
      /var/lib/overgraph/uploads /var/lib/overgraph/processed \
      /var/log/overgraph /run/overgraph /run/sshd /home/user/.ssh; \
    chown -R overgraph-web:overgraph-web /var/lib/overgraph /var/log/overgraph; \
    chown root:overgraph-bot /run/overgraph; \
    chmod 0770 /run/overgraph; \
    chown user:overgraph-web /home/user /home/user/.ssh; \
    chmod 0750 /home/user /home/user/.ssh

COPY --from=mongo-package /mongodb/usr/bin/mongod /usr/local/bin/mongod
COPY --from=node-deps /opt/overgraph/node_modules /opt/overgraph/node_modules
COPY --from=ffmpeg-build /opt/ffmpeg/bin/ffmpeg /usr/local/bin/ffmpeg
COPY --from=nreport-build /out/nreport /usr/local/bin/Nreport/nreport

COPY package.json seed.js server.js bot.js healthcheck.js /opt/overgraph/
COPY public/ /opt/overgraph/public/
COPY scripts/entrypoint.sh /usr/local/bin/overgraph-entrypoint
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY flags/account.txt /opt/overgraph/seeds/account.txt
COPY flags/admin_console.txt /opt/overgraph/bot-seeds/admin_console.txt
COPY flags/user.txt /home/user/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    mkdir -p /opt/overgraph/public/spa/assets; \
    cp /opt/overgraph/node_modules/angular/angular.min.js /opt/overgraph/public/spa/assets/angular.min.js; \
    cp /opt/overgraph/node_modules/angular-route/angular-route.min.js /opt/overgraph/public/spa/assets/angular-route.min.js; \
    cp /opt/overgraph/node_modules/angular/LICENSE.md /opt/overgraph/public/spa/assets/angular.LICENSE.md; \
    chown -R root:overgraph-web /opt/overgraph/seeds; \
    chmod 0440 /opt/overgraph/seeds/account.txt; \
    chown -R root:overgraph-bot /opt/overgraph/bot-seeds; \
    chmod 0440 /opt/overgraph/bot-seeds/admin_console.txt; \
    if runuser -u overgraph-web -- test -r /opt/overgraph/bot-seeds/admin_console.txt; then exit 1; fi; \
    runuser -u overgraph-bot -- test -r /opt/overgraph/bot-seeds/admin_console.txt; \
    chown user:user /home/user/user.txt; \
    chmod 0600 /home/user/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown root:root /usr/local/bin/overgraph-entrypoint /usr/local/bin/Nreport/nreport; \
    chmod 0755 /usr/local/bin/overgraph-entrypoint /usr/local/bin/Nreport/nreport /usr/local/bin/ffmpeg; \
    nginx -t; \
    ssh-keygen -A; \
    sshd -t; \
    rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub; \
    if ldd /usr/local/bin/mongod | grep -q 'not found'; then exit 1; fi; \
    /usr/local/bin/ffmpeg -protocols | grep -q 'concat'; \
    /usr/local/bin/ffmpeg -protocols | grep -q 'subfile'; \
    /usr/local/bin/ffmpeg -formats | grep -E '^[[:space:]]*D.*hls' ; \
    node --check /opt/overgraph/server.js; \
    node --check /opt/overgraph/bot.js

WORKDIR /opt/overgraph
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=180s --retries=5 \
  CMD ["node", "/opt/overgraph/healthcheck.js"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/overgraph-entrypoint"]
