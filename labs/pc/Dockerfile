FROM python:3.10-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PC_DB_PATH=/opt/app/sqlite.db

RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-server \
        curl \
        ca-certificates \
        libcurl4-openssl-dev \
        libssl-dev \
        gcc \
        g++ \
        libffi-dev \
        sqlite3 \
        iproute2 \
        net-tools \
        procps \
    && rm -rf /var/lib/apt/lists/*

# Install gRPC runtime + compiler and upstream vulnerable pyLoad 0.5.0b3.dev30
RUN pip install --no-cache-dir \
        "grpcio==1.59.3" \
        "grpcio-tools==1.59.3" \
        "grpcio-reflection==1.59.3" \
        "PyJWT==2.8.0" \
        "protobuf==4.25.1" \
        "pyload-ng==0.5.0b3.dev30" \
        "Flask==2.2.5" \
        "Werkzeug==2.2.3" \
        "Jinja2<3.2" \
        "js2py==0.74" \
    && apt-get purge -y --auto-remove gcc g++ libcurl4-openssl-dev libssl-dev libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Create low-privileged user sau matching HTB PC
RUN useradd -m -s /bin/bash sau \
    && echo 'sau:HereIsYourPassWord1431' | chpasswd \
    && sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config \
    && sed -i 's/PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config

# Set up SimpleApp gRPC service in /opt/app
WORKDIR /opt/app
COPY app/app.proto app/init_db.py app/app.py /opt/app/
RUN python3 -m grpc_tools.protoc -I/opt/app --python_out=/opt/app --grpc_python_out=/opt/app /opt/app/app.proto \
    && python3 /opt/app/init_db.py

# Pre-configure pyLoad to bind WebUI strictly to 127.0.0.1:8000 and enable Click'n'Load on 127.0.0.1:9666
RUN mkdir -p /root/.pyload/settings \
    && cat <<'CFG' > /root/.pyload/settings/pyload.cfg
version: 2

webui - "Web Interface":
	bool activated : "Activated" = True
	str host : "IP address" = 127.0.0.1
	int port : "Port" = 8000
	str prefix : "Path prefix" = 
	bool develop : "Development mode" = False
	bool use_ssl : "Use HTTPS" = False
	str ssl_certchain : "CA's intermediate certificate bundle" = 
	str ssl_certfile : "SSL Certificate" = ssl.crt
	str ssl_keyfile : "SSL Key" = ssl.key
	int session_lifetime : "Session lifetime (minutes)" = 44640
CFG
RUN cat <<'PCFG' > /root/.pyload/settings/plugins.cfg
version: 2

ClickNLoad - "ClickNLoad":
	queue;collector dest : "Add packages to" = collector
	bool enabled : "Activated" = True
	bool extern : "Listen for external connections" = False
	int port : "Port" = 9666
PCFG

# Place versioned Flags from manifest
COPY flags/manifest.json /tmp/flag-manifest.json
RUN python3 - <<'PY'
import json
from pathlib import Path

manifest = json.loads(Path("/tmp/flag-manifest.json").read_text(encoding="utf-8"))
by_id = {f["id"]: f for f in manifest["flags"]}

user_path = Path(by_id["user"]["location"])
user_path.parent.mkdir(parents=True, exist_ok=True)
user_path.write_text(by_id["user"]["value"] + "\n", encoding="utf-8")

root_path = Path(by_id["root"]["location"])
root_path.parent.mkdir(parents=True, exist_ok=True)
root_path.write_text(by_id["root"]["value"] + "\n", encoding="utf-8")
PY
RUN chown root:sau /home/sau/user.txt && chmod 0640 /home/sau/user.txt \
    && chown root:root /root/root.txt && chmod 0600 /root/root.txt \
    && rm -f /tmp/flag-manifest.json

COPY scripts/entrypoint.sh /usr/local/bin/pc-entrypoint.sh
COPY scripts/healthcheck.sh /usr/local/bin/pc-healthcheck.sh
RUN chmod 0755 /usr/local/bin/pc-entrypoint.sh /usr/local/bin/pc-healthcheck.sh

EXPOSE 22 50051

HEALTHCHECK --interval=10s --timeout=5s --start-period=20s --retries=6 \
    CMD ["/usr/local/bin/pc-healthcheck.sh"]

ENTRYPOINT ["/usr/local/bin/pc-entrypoint.sh"]
