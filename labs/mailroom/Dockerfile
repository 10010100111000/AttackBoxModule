FROM mongo:6.0

ENV DEBIAN_FRONTEND=noninteractive
ENV NODE_PATH=/opt/mailroom/app/node_modules

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    iputils-ping \
    nginx \
    strace \
    sudo \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash matthew \
    && useradd -m -s /bin/bash tristan \
    && echo "tristan:TristanMail2023!Secure" | chpasswd \
    && echo "tristan ALL=(root) NOPASSWD: /bin/cat /root/root.txt" > /etc/sudoers.d/tristan \
    && chmod 440 /etc/sudoers.d/tristan \
    && echo "flag{mailroom_user_matthew_8f3a1c2d}" > /home/matthew/user.txt \
    && chown matthew:matthew /home/matthew/user.txt \
    && chmod 644 /home/matthew/user.txt \
    && echo "flag{mailroom_root_tristan_4e9b7a10}" > /root/root.txt \
    && chmod 600 /root/root.txt

WORKDIR /opt/mailroom
COPY app/package.json /opt/mailroom/app/package.json
RUN cd /opt/mailroom/app && npm install --omit=dev

COPY app /opt/mailroom/app
COPY scripts /opt/mailroom/scripts
COPY flags /opt/mailroom/flags
COPY config/nginx.conf /etc/nginx/sites-available/default

RUN chmod +x /opt/mailroom/scripts/entrypoint.sh

EXPOSE 80

HEALTHCHECK --interval=10s --timeout=5s --start-period=20s --retries=5 \
  CMD curl -fsS http://127.0.0.1/health >/dev/null || exit 1

ENTRYPOINT ["/opt/mailroom/scripts/entrypoint.sh"]
