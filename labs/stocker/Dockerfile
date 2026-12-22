FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Etc/UTC
ENV PUPPETEER_CACHE_DIR=/opt/puppeteer

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gnupg \
    nginx \
    openssh-server \
    sudo \
    xz-utils \
    procps \
    iproute2 \
    fonts-liberation \
    libasound2 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libatspi2.0-0 \
    libcairo2 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libx11-6 \
    libx11-xcb1 \
    libxcb-dri3-0 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    libxshmfence1 \
    libxss1 \
    libxtst6 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://pgp.mongodb.com/server-4.4.asc \
      | gpg --dearmor -o /usr/share/keyrings/mongodb-server-4.4.gpg \
    && echo "deb [ arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-4.4.gpg ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/4.4 multiverse" \
      > /etc/apt/sources.list.d/mongodb-org-4.4.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
      mongodb-org-server=4.4.29 \
      mongodb-org-shell=4.4.29 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://nodejs.org/dist/v18.12.1/node-v18.12.1-linux-x64.tar.xz \
      | tar -xJ --strip-components=1 -C /usr/local \
    && node --version | grep -Fx 'v18.12.1'

RUN useradd -m -s /bin/bash angoose \
    && mkdir -p /var/run/sshd /var/lib/mongodb /var/log/mongodb /var/www/stocker/public /var/www/dev /opt/puppeteer \
    && chown -R mongodb:mongodb /var/lib/mongodb /var/log/mongodb \
    && printf '%s\n' '(ALL) NOPASSWD: /usr/bin/node /usr/local/scripts/*.js' > /etc/sudoers.d/angoose \
    && chmod 440 /etc/sudoers.d/angoose

WORKDIR /var/www/dev
COPY dev/package.json /var/www/dev/package.json
RUN npm install --omit=dev \
    && chmod -R a+rX /opt/puppeteer

COPY dev/ /var/www/dev/
COPY public/ /var/www/stocker/public/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/ /usr/local/scripts/
COPY flags/ /opt/stocker/flags/
COPY scripts/entrypoint.sh /usr/local/sbin/stocker-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/stocker-healthcheck

RUN chown -R www-data:www-data /var/www/dev /var/www/stocker \
    && chmod 640 /var/www/dev/index.js \
    && chmod 750 /usr/local/scripts \
    && chmod 640 /usr/local/scripts/*.js \
    && chmod 750 /usr/local/sbin/stocker-entrypoint /usr/local/sbin/stocker-healthcheck \
    && cp /opt/stocker/flags/user.txt /home/angoose/user.txt \
    && chown angoose:angoose /home/angoose/user.txt \
    && chmod 600 /home/angoose/user.txt \
    && cp /opt/stocker/flags/root.txt /root/root.txt \
    && chmod 600 /root/root.txt \
    && visudo -cf /etc/sudoers.d/angoose \
    && rm -f /etc/ssh/ssh_host_* \
    && nginx -t

EXPOSE 22 80

HEALTHCHECK --interval=10s --timeout=5s --start-period=35s --retries=6 \
  CMD /usr/local/sbin/stocker-healthcheck

ENTRYPOINT ["/usr/local/sbin/stocker-entrypoint"]
