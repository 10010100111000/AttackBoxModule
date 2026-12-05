FROM maven:3.9.9-eclipse-temurin-21 AS apoc-build
WORKDIR /build
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*
RUN curl --fail --silent --show-error --location \
      "https://dist.neo4j.org/neo4j-community-5.26.0-unix.tar.gz" \
      -o "/tmp/neo4j-community-5.26.0-unix.tar.gz" \
 && echo "ad8ac3398606145502b8f489530bbd39333707ae4668156af16b6086b5b037d7  /tmp/neo4j-community-5.26.0-unix.tar.gz" | sha256sum -c --strict \
 && tar -xzf "/tmp/neo4j-community-5.26.0-unix.tar.gz" -C /opt \
 && mv "/opt/neo4j-community-5.26.0" /opt/neo4j \
 && rm -f "/tmp/neo4j-community-5.26.0-unix.tar.gz"
COPY java/src ./src
RUN mkdir -p /build/classes \
 && javac --release 21 -cp "/opt/neo4j/lib/*" -d /build/classes $(find src -name '*.java') \
 && jar --create --file /build/custom-apoc-extension-1.0-SNAPSHOT.jar -C /build/classes .
RUN jlink --add-modules ALL-MODULE-PATH --strip-debug --no-man-pages --no-header-files --compress=2 --output /opt/java-runtime

# Graph ASM itself uses the Python 3.9 runtime observed on the reference host.
FROM python:3.9.25-slim-bookworm AS app-python
COPY requirements.txt /tmp/requirements.txt
RUN python -m venv --copies /opt/graphasm/venv \
 && /opt/graphasm/venv/bin/pip install --no-cache-dir --no-compile --disable-pip-version-check \
      -r /tmp/requirements.txt \
 && find /opt/graphasm/venv -type d -name __pycache__ -prune -exec rm -rf {} +

# BBOT 2.1.0.4939rc0 uses the Ubuntu 24.04 system Python 3.12 runtime.
FROM ubuntu:24.04 AS bbot-build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates python3 python3-venv python3-pip \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/*
RUN /usr/bin/python3 -m venv /opt/bbot-venv \
 && /opt/bbot-venv/bin/pip install --no-cache-dir --no-compile --disable-pip-version-check \
      "bbot==2.1.0.4939rc0" \
 && find /opt/bbot-venv -type d -name __pycache__ -prune -exec rm -rf {} +

FROM ubuntu:24.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    NEO4J_HOME=/opt/neo4j \
    NEO4J_CONF=/etc/neo4j \
    JAVA_HOME=/opt/java-runtime \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash ca-certificates curl \
      python3 nginx openssh-server sudo passwd procps tini \
      libmagic1 libpcap0.8 \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/*

COPY --from=app-python /usr/local /usr/local
COPY --from=app-python /opt/graphasm/venv /opt/graphasm/venv
COPY --from=bbot-build /opt/bbot-venv /opt/bbot-venv
COPY --from=apoc-build /opt/neo4j /opt/neo4j
COPY --from=apoc-build /opt/java-runtime /opt/java-runtime
RUN cp /usr/local/lib/libpython3.9.so.1.0 /opt/graphasm/venv/lib/ \
 && LD_LIBRARY_PATH=/usr/local/lib /opt/graphasm/venv/bin/python --version
RUN rm -f /usr/local/bin/pip /usr/local/bin/pip3 /usr/local/bin/pip3.9

RUN groupadd --system --gid 111 neo4j \
 && useradd --system --uid 110 --gid neo4j --home-dir /var/lib/neo4j --create-home --shell /bin/bash neo4j \
 && useradd --system --uid 1001 --create-home --home-dir /opt/graphasm --shell /usr/sbin/nologin graphapp \
 && existing_user="$(getent passwd 1000 | cut -d: -f1 || true)" \
 && if [ -n "$existing_user" ]; then userdel "$existing_user"; fi \
 && existing_group="$(getent group 1000 | cut -d: -f1 || true)" \
 && if [ -n "$existing_group" ]; then groupdel "$existing_group" || true; fi \
 && groupadd --gid 1000 graphasm \
 && useradd --uid 1000 --gid graphasm --create-home --home-dir /home/graphasm --shell /bin/bash graphasm \
 && echo 'graphasm:cU4btyib.20xtCMCXkBmerhK' | chpasswd \
 && mkdir -p /etc/neo4j /etc/graphasm /var/lib/neo4j/data /var/lib/neo4j/plugins \
      /var/lib/neo4j/import /var/lib/neo4j/run /var/lib/neo4j/certificates \
      /var/lib/neo4j/labs /var/lib/neo4j/licenses /var/lib/neo4j/products \
      /var/log/neo4j /var/www/graphasm/testing /run/sshd \
      /opt/graphasm/app /opt/graphasm/scripts \
 && chown -R neo4j:neo4j /var/lib/neo4j /var/log/neo4j \
 && chown -R graphapp:graphapp /opt/graphasm

COPY config/neo4j.conf /etc/neo4j/neo4j.conf
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY --from=apoc-build /build/custom-apoc-extension-1.0-SNAPSHOT.jar \
     /var/lib/neo4j/plugins/custom-apoc-extension-1.0-SNAPSHOT.jar
RUN install -m 0755 /opt/bbot-venv/bin/bbot /usr/local/bin/bbot \
 && printf '%s\n' 'graphasm ALL=(ALL) NOPASSWD: /usr/local/bin/bbot' > /etc/sudoers.d/graphasm-bbot \
 && chmod 0440 /etc/sudoers.d/graphasm-bbot \
 && visudo -cf /etc/sudoers.d/graphasm-bbot

COPY app/ /opt/graphasm/app/
COPY scripts/seed.py /opt/graphasm/scripts/seed.py
COPY scripts/entrypoint.sh /usr/local/bin/cypher-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/cypher-healthcheck
COPY site/ /var/www/graphasm/
COPY app/static/ /var/www/graphasm/assets/
COPY --from=apoc-build /build/custom-apoc-extension-1.0-SNAPSHOT.jar \
     /var/www/graphasm/testing/custom-apoc-extension-1.0-SNAPSHOT.jar
COPY flags/web.txt /tmp/cypher-web.flag
COPY flags/user.txt /home/graphasm/user.txt
COPY flags/root.txt /root/root.txt

RUN install -o root -g graphapp -m 0640 /tmp/cypher-web.flag /etc/graphasm/web.flag \
 && rm -f /tmp/cypher-web.flag \
 && chown graphasm:graphasm /home/graphasm/user.txt \
 && chmod 0400 /home/graphasm/user.txt \
 && chown root:root /root/root.txt \
 && chmod 0400 /root/root.txt \
 && printf '%s\n' 'neo4j-admin dbms set-initial-password cU4btyib.20xtCMCXkBmerhK' \
      > /var/lib/neo4j/.bash_history \
 && chown neo4j:neo4j /var/lib/neo4j/.bash_history \
 && chmod 0644 /var/lib/neo4j/.bash_history \
 && cat > /etc/graphasm/app.env <<'EOF'
NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=cU4btyib.20xtCMCXkBmerhK
SESSION_SECRET=graphasm-session-key-for-isolated-training-only
WEB_FLAG_FILE=/etc/graphasm/web.flag
EOF
RUN chown root:graphapp /etc/graphasm/app.env \
 && chmod 0640 /etc/graphasm/app.env \
 && chown -R graphapp:graphapp /opt/graphasm \
 && chown -R root:root /var/www/graphasm \
 && chmod 0755 /usr/local/bin/cypher-entrypoint /usr/local/bin/cypher-healthcheck \
 && ssh-keygen -A \
 && nginx -t \
 && /opt/graphasm/venv/bin/python -m py_compile /opt/graphasm/app/main.py /opt/graphasm/scripts/seed.py \
 && /usr/sbin/sshd -t \
 && rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub

ENV PATH="/opt/java-runtime/bin:/opt/bbot-venv/bin:/opt/neo4j/bin:/opt/graphasm/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
WORKDIR /opt/graphasm/app
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=3 \
  CMD ["/usr/local/bin/cypher-healthcheck"]
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/cypher-entrypoint"]
