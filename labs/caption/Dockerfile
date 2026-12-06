# syntax=docker/dockerfile:1.7

FROM ubuntu:22.04 AS proxy-build
ENV DEBIAN_FRONTEND=noninteractive
ARG HAPROXY_VERSION=2.0.3
ARG VARNISH_VERSION=6.6.2

RUN apt-get update && apt-get install -y --no-install-recommends \
    autoconf automake build-essential ca-certificates curl libedit-dev \
    libjemalloc-dev libncurses-dev libnghttp2-dev libpcre2-dev libpcre3-dev libssl-dev libtool \
    libunwind-dev pkg-config python3-docutils python3-sphinx zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /tmp/build /opt/varnish-stage \
    && curl -fsSL "https://www.haproxy.org/download/2.0/src/haproxy-${HAPROXY_VERSION}.tar.gz" -o /tmp/build/haproxy.tar.gz \
    && tar -xzf /tmp/build/haproxy.tar.gz -C /tmp/build \
    && grep -RIl '#if SSL_OP_NO_TLSv1_3' "/tmp/build/haproxy-${HAPROXY_VERSION}" | xargs -r sed -i 's/#if SSL_OP_NO_TLSv1_3/#ifdef SSL_OP_NO_TLSv1_3/g' \
    && make -C "/tmp/build/haproxy-${HAPROXY_VERSION}" -j"$(nproc)" TARGET=linux-glibc USE_PCRE2=1 USE_ZLIB=1 USE_OPENSSL=1 \
    && make -C "/tmp/build/haproxy-${HAPROXY_VERSION}" install PREFIX=/usr/local \
    && curl -fsSL "https://varnish-cache.org/_downloads/varnish-${VARNISH_VERSION}.tgz" -o /tmp/build/varnish.tgz \
    && tar -xzf /tmp/build/varnish.tgz -C /tmp/build \
    && cd "/tmp/build/varnish-${VARNISH_VERSION}" \
    && ./configure --prefix=/usr --localstatedir=/var --sysconfdir=/etc --with-unwind --with-jemalloc \
    && make -j"$(nproc)" \
    && make DESTDIR=/opt/varnish-stage install \
    && /usr/local/sbin/haproxy -v \
    && rm -rf /tmp/build

FROM golang:1.22-bookworm AS logservice-build
RUN apt-get update && apt-get install -y --no-install-recommends thrift-compiler \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY services/logservice/ ./
RUN thrift --gen go log_service.thrift \
    && test -d gen-go/log_service \
    && go mod tidy \
    && mkdir -p /out \
    && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/logservice .

FROM ubuntu:22.04 AS gitbucket-seed
ENV DEBIAN_FRONTEND=noninteractive
ARG GITBUCKET_VERSION=4.40.0
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl git openjdk-11-jre-headless python3 python3-requests thrift-compiler \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/gitbucket /home/gitbucket/.gitbucket /seed-output /src/portal /src/logservice \
    && curl -fsSL "https://github.com/gitbucket/gitbucket/releases/download/${GITBUCKET_VERSION}/gitbucket.war" \
       -o /opt/gitbucket/gitbucket.war
WORKDIR /seed
COPY scripts/seed_gitbucket.py /seed/seed_gitbucket.py
COPY config/portal-source/ /src/portal/
COPY services/logservice/ /src/logservice/
RUN python3 /seed/seed_gitbucket.py

FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright \
    CAPTION_DB=/var/lib/caption/portal.db \
    CAPTION_FLAG_DIR=/opt/caption/flags

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl fonts-liberation git iproute2 libasound2 libatk-bridge2.0-0 \
    libatk1.0-0 libatspi2.0-0 libedit2 libfontconfig1 libgbm1 libgtk-3-0 \
    libjemalloc2 libncurses6 libnghttp2-14 libnss3 libpango-1.0-0 libpcre2-8-0 \
    libssl3 libpcre3 libunwind8 libx11-xcb1 libxcomposite1 libxdamage1 libxfixes3 \
    libxkbcommon0 libxrandr2 libxss1 libxtst6 gcc libc6-dev openjdk-11-jre-headless openssh-server \
    openssl procps python3 python3-pip python3-venv supervisor tini zlib1g \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system varnish \
    && groupadd --system haproxy \
    && useradd --system --create-home --home-dir /home/gitbucket --shell /usr/sbin/nologin gitbucket \
    && useradd --system --create-home --home-dir /home/caption-web --shell /usr/sbin/nologin caption-web \
    && useradd --create-home --home-dir /home/margo --shell /bin/bash margo \
    && useradd --uid 1001 --create-home --home-dir /home/ruth --shell /bin/bash ruth \
    && useradd --system --no-create-home --gid varnish --shell /usr/sbin/nologin vcache \
    && useradd --system --no-create-home --gid haproxy --shell /usr/sbin/nologin haproxy \
    && mkdir -p /opt/caption/bin /opt/caption/flags /opt/gitbucket /etc/caption \
       /etc/haproxy /etc/varnish /var/lib/caption /var/log/supervisor \
       /var/lib/varnish /var/varnish /var/log/varnish /run/varnish \
       /home/margo/.ssh /home/margo/logs /root/logservice /run/sshd

COPY --from=proxy-build /usr/local/sbin/haproxy /usr/local/sbin/haproxy
COPY --from=proxy-build /opt/varnish-stage/usr/ /usr/
COPY --from=logservice-build /out/logservice /opt/caption/bin/logservice
COPY --from=logservice-build /src/ /root/logservice/
COPY --from=gitbucket-seed /opt/gitbucket/gitbucket.war /opt/gitbucket/gitbucket.war
COPY --from=gitbucket-seed --chown=gitbucket:gitbucket /home/gitbucket/.gitbucket /home/gitbucket/.gitbucket
COPY --from=gitbucket-seed /seed-output/portal.env /etc/caption/portal.env

COPY app/ /opt/caption/app/
COPY bot/ /opt/caption/bot/
COPY config/haproxy.cfg /etc/haproxy/haproxy.cfg
COPY config/default.vcl /etc/varnish/default.vcl
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY scripts/entrypoint.sh scripts/healthcheck.sh scripts/smoke-test.sh /opt/caption/scripts/
COPY flags/ /opt/caption/flags/
COPY requirements.txt /opt/caption/requirements.txt

RUN python3 -m venv /opt/caption/venv \
    && /opt/caption/venv/bin/pip install --no-cache-dir -r /opt/caption/requirements.txt \
    && /opt/caption/venv/bin/python -m playwright install-deps chromium \
    && PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright /opt/caption/venv/bin/python -m playwright install chromium \
    && mkdir -p /tmp/sb-admin /opt/caption/app/static/vendor \
    && curl -fsSL "https://github.com/StartBootstrap/startbootstrap-sb-admin/archive/adde34b9616b9840c4da756323131f59ac445090.tar.gz" -o /tmp/sb-admin.tar.gz \
    && tar -xzf /tmp/sb-admin.tar.gz -C /tmp/sb-admin --strip-components=1 \
    && cp /tmp/sb-admin/dist/css/styles.css /opt/caption/app/static/vendor/sb-admin.css \
    && cp /tmp/sb-admin/dist/js/scripts.js /opt/caption/app/static/vendor/sb-admin.js \
    && cp /tmp/sb-admin/LICENSE /opt/caption/app/static/vendor/sb-admin.LICENSE \
    && rm -rf /tmp/sb-admin /tmp/sb-admin.tar.gz \
    && printf '%s\n' "$(openssl rand -hex 32)" > /etc/varnish/secret \
    && chmod 0600 /etc/varnish/secret \
    && chown -R caption-web:caption-web /opt/caption /opt/ms-playwright /var/lib/caption \
    && chown -R gitbucket:gitbucket /home/gitbucket \
    && chown -R margo:margo /home/margo \
    && chown root:ruth /home/ruth \
    && chmod 0700 /home/ruth \
    && chmod 0700 /home/margo/.ssh \
    && ssh-keygen -q -t ecdsa -b 521 -N "" -f /home/margo/.ssh/id_ecdsa \
    && cp /home/margo/.ssh/id_ecdsa.pub /home/margo/.ssh/authorized_keys \
    && chown margo:margo /home/margo/.ssh/authorized_keys \
    && chmod 0600 /home/margo/.ssh/id_ecdsa /home/margo/.ssh/authorized_keys \
    && chmod 0640 /etc/caption/portal.env \
    && chown root:caption-web /etc/caption/portal.env \
    && chmod +x /opt/caption/scripts/*.sh \
    && echo "/usr/lib/varnish" > /etc/ld.so.conf.d/varnish.conf \
    && ldconfig \
    && /usr/local/sbin/haproxy -v \
    && /usr/sbin/varnishd -V

EXPOSE 22 80 8080
HEALTHCHECK --interval=20s --timeout=8s --start-period=150s --retries=5 CMD ["/opt/caption/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini", "--", "/opt/caption/scripts/entrypoint.sh"]
