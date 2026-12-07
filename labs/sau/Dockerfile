# syntax=docker/dockerfile:1.7

# Request Baskets 1.2.1: build from the immutable upstream commit resolved by
# the annotated v1.2.1 tag. Do not use the upstream Dockerfile's floating tags.
FROM golang:1.19.13-bookworm AS baskets-build
ARG BASKETS_COMMIT=a36e2ae402204050ce42a78d750785b4b10e7958
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /src/request-baskets
# Request Baskets 1.2.1 duplicates #create_basket on the outer panel and form.
# Rename only the panel so the existing jQuery submit handler binds to the form.
RUN git init \
 && git remote add origin https://github.com/darklynx/request-baskets.git \
 && git fetch --depth 1 origin "${BASKETS_COMMIT}" \
 && git checkout --detach FETCH_HEAD \
 && test "$(git rev-parse HEAD)" = "${BASKETS_COMMIT}" \
 && sed -i 's/id="create_basket">/id="create_basket_panel">/' web/index.html \
 && grep -Fq 'id="create_basket_panel">' web/index.html \
 && grep -Fq '<form id="create_basket" class="navbar-form">' web/index.html \
 && grep -Fq '$("#create_basket").on("submit"' web/index.html \
 && go mod download \
 && mkdir -p /out \
 && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath \
      -ldflags="-s -w -X main.GitVersion=v1.2.1 -X main.GitCommit=${BASKETS_COMMIT} -X main.GitCommitShort=a36e2ae" \
      -o /out/request-baskets .

# Maltrail archive 0.53 as indexed by the historical FreeBSD ports distinfo.
# The upstream Git repository no longer serves this historical ref. The exact
# archive size and SHA-256 are verified before extraction.
FROM ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214 AS maltrail-source
ARG MALTRAIL_ARCHIVE_SHA256=065b00e6d8f851439c7b004ea5bf1ed8035f457740d44b7ec266bd54252e4d09
ARG MALTRAIL_ARCHIVE_SIZE=7061555
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates tar \
 && rm -rf /var/lib/apt/lists/*
RUN set -eux; \
    curl -kfsSL --retry 4 --max-time 90 \
      https://distcache.us-west.freebsd.org/ports-distfiles/stamparm-maltrail-0.53_GH0.tar.gz \
      -o /tmp/maltrail-0.53.tar.gz; \
    test "$(stat -c %s /tmp/maltrail-0.53.tar.gz)" = "${MALTRAIL_ARCHIVE_SIZE}"; \
    echo "${MALTRAIL_ARCHIVE_SHA256}  /tmp/maltrail-0.53.tar.gz" | sha256sum -c -; \
    mkdir -p /opt/maltrail; \
    tar -xzf /tmp/maltrail-0.53.tar.gz --strip-components=1 -C /opt/maltrail; \
    test -s /opt/maltrail/html/js/main.js; \
    grep -Fq 'window.location.href = "/";' /opt/maltrail/html/js/main.js; \
    sed -i \
      -e 's|window.location.href = "/";|window.location.href = ".";|' \
      -e 's|Papa.SCRIPT_PATH = "/js/papaparse.min.js"|Papa.SCRIPT_PATH = "js/papaparse.min.js"|' \
      -e 's|location.origin + "/|location.origin + location.pathname + "|g' \
      -e 's|$.ajax("/|$.ajax("|g' \
      /opt/maltrail/html/js/main.js; \
    grep -Fq 'window.location.href = ".";' /opt/maltrail/html/js/main.js; \
    grep -Fq 'Papa.SCRIPT_PATH = "js/papaparse.min.js"' /opt/maltrail/html/js/main.js; \
    grep -Fq 'location.origin + location.pathname + "counts?' /opt/maltrail/html/js/main.js; \
    test -s /opt/maltrail/core/httpd.py; \
    grep -Fq 'subprocess.check_output' /opt/maltrail/core/httpd.py; \
    grep -Fq 'shell=True' /opt/maltrail/core/httpd.py; \
    test -s /opt/maltrail/LICENSE

FROM ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214 AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash bsdutils ca-certificates curl iproute2 libcap2-bin openssh-server \
      procps python3 rsyslog supervisor util-linux \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --home-dir /home/puma --shell /bin/bash puma \
 && passwd -l puma \
 && useradd --system --create-home --home-dir /var/lib/request-baskets \
      --shell /usr/sbin/nologin rbaskets \
 && mkdir -p /run/sshd /run/supervisor /var/log/maltrail \
      /home/puma/.maltrail /var/lib/request-baskets /etc/maltrail \
      /usr/share/doc/request-baskets /usr/share/doc/maltrail \
 && chown -R puma:puma /home/puma /var/log/maltrail \
 && chown -R rbaskets:rbaskets /var/lib/request-baskets \
 && python_bin="$(readlink -f "$(command -v python3)")" \
 && setcap cap_net_bind_service=+ep "$python_bin" \
 && sed -i '/imklog/d' /etc/rsyslog.conf \
 && test -x /usr/bin/logger

COPY --from=baskets-build /out/request-baskets /usr/local/bin/request-baskets
COPY --from=baskets-build /src/request-baskets/LICENSE /usr/share/doc/request-baskets/LICENSE
COPY --from=maltrail-source /opt/maltrail /opt/maltrail
COPY --from=maltrail-source /opt/maltrail/LICENSE /usr/share/doc/maltrail/LICENSE
COPY config/maltrail.conf /etc/maltrail/maltrail.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY scripts/entrypoint.sh /usr/local/bin/sau-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/sau-healthcheck
COPY flags/user.txt /home/puma/user.txt

RUN set -eux; \
    chmod 0755 /usr/local/bin/request-baskets /usr/local/bin/sau-entrypoint /usr/local/bin/sau-healthcheck; \
    chown puma:puma /home/puma/user.txt; \
    chmod 0400 /home/puma/user.txt; \
    chown root:root /etc/maltrail/maltrail.conf /etc/ssh/sshd_config; \
    chmod 0644 /etc/maltrail/maltrail.conf /etc/ssh/sshd_config; \
    chown -R puma:puma /home/puma/.maltrail /var/log/maltrail; \
    chown -R rbaskets:rbaskets /var/lib/request-baskets; \
    test "$(stat -c '%U:%a' /home/puma/user.txt)" = "puma:400"; \
    test -s /usr/share/doc/request-baskets/LICENSE; \
    test -s /usr/share/doc/maltrail/LICENSE; \
    runuser -u puma -- env HOME=/home/puma USER=puma LOGNAME=puma /usr/bin/python3 /opt/maltrail/core/update.py -c /etc/maltrail/maltrail.conf --offline; \
    test -s /home/puma/.maltrail/trails.csv; \
    grep -Fq 'VERSION = "0.52"' /opt/maltrail/core/settings.py; \
    grep -Fq 'subprocess.check_output' /opt/maltrail/core/httpd.py; \
    grep -Fq 'shell=True' /opt/maltrail/core/httpd.py; \
    ssh-keygen -A; \
    /usr/sbin/sshd -t -f /etc/ssh/sshd_config; \
    rm -f /etc/ssh/ssh_host_*

EXPOSE 22/tcp 55555/tcp
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=10s --timeout=8s --start-period=15s --retries=3 \
  CMD ["/usr/local/bin/sau-healthcheck"]
ENTRYPOINT ["/usr/local/bin/sau-entrypoint"]
