# Original HTB Postman: Ubuntu 18.04 / Apache 2.4.29 / Redis 4.0.9 / Webmin 1.910.
# Built on lightweight debian:bookworm-slim so native apt-get works directly with the
# real upstream Webmin 1.910 release (CVE-2019-12840 in package-updates/update.cgi).
FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 \
    ca-certificates \
    curl \
    libauthen-pam-perl \
    libio-pty-perl \
    libnet-ssleay-perl \
    openssh-server \
    openssl \
    perl \
    procps \
    redis-server \
    redis-tools \
 && rm -rf /var/lib/apt/lists/* /var/www/html/*

# Create Matt (UID 1000) with hashed password and give redis a bash shell for SSH foothold
RUN useradd -m -u 1000 -d /home/Matt -s /bin/bash Matt \
 && usermod -p '$6$pm2019$Mf28hlDPKWY0uJ9tklDeW3WiX2RjsnCpW2FZ4BV35T6ggVQSXaL9oLFsfYYN1IcnK7k4E4I3D28YtnuCzz4su/' Matt \
 && usermod -d /var/lib/redis -s /bin/bash redis \
 && mkdir -p /var/www/html/images \
             /var/www/html/upload \
             /var/www/html/css \
             /var/www/html/js \
             /var/www/html/fonts \
             /var/lib/redis/.ssh \
             /run/sshd \
             /run/redis \
             /var/log/redis \
             /var/webmin

# Install real upstream Webmin 1.910 (CVE-2019-12840) pinned by SHA-256
RUN set -eux; \
    curl -fsSL "https://github.com/webmin/webmin/archive/refs/tags/1.910.tar.gz" -o /tmp/webmin-1.910.tar.gz; \
    echo "528e88b45e1ed580fd677d6be2a2ecdefe9f02dddaf1c60b06b69d4a71cfafcc  /tmp/webmin-1.910.tar.gz" | sha256sum -c -; \
    mkdir -p /opt/webmin; \
    tar -xzf /tmp/webmin-1.910.tar.gz --strip-components=1 -C /opt/webmin; \
    rm -f /tmp/webmin-1.910.tar.gz; \
    cd /opt/webmin; \
    config_dir=/etc/webmin \
    var_dir=/var/webmin \
    perl=/usr/bin/perl \
    autoos=1 \
    port=10000 \
    login=admin \
    password="$(openssl rand -hex 16)" \
    ssl=1 \
    atboot=0 \
    nouninstall=1 \
    nostart=1 \
    tempdir=/tmp/.webmin \
    ./setup.sh >/dev/null; \
    sed -i 's/^preload=.*/preload=0/' /etc/webmin/miniserv.conf; \
    printf 'referers_none=1\npasswd_mode=0\n' >> /etc/webmin/config; \
    printf 'Matt:x:0\n' >> /etc/webmin/miniserv.users; \
    printf 'Matt: package-updates\n' >> /etc/webmin/webmin.acl; \
    rm -rf /tmp/.webmin /opt/webmin/*/lang/[!e]* /opt/webmin/lang/[!e]*

COPY config/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY config/redis.conf /etc/redis/redis.conf
COPY config/ssh/id_rsa.bak /opt/id_rsa.bak
COPY site/index.html /var/www/html/index.html
COPY scripts/entrypoint.sh /usr/local/bin/postman-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/postman-healthcheck

RUN set -eux; \
    sed -i 's/^#PubkeyAuthentication.*/PubkeyAuthentication yes/; s/^PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config; \
    sed -i 's/^#PasswordAuthentication.*/PasswordAuthentication yes/; s/^PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config; \
    printf '\nDenyUsers Matt\n' >> /etc/ssh/sshd_config; \
    chown Matt:Matt /opt/id_rsa.bak; \
    chmod 0755 /opt/id_rsa.bak; \
    chown -R redis:redis /var/lib/redis; \
    chmod 0700 /var/lib/redis/.ssh; \
    chmod 0644 /etc/redis/redis.conf /var/www/html/index.html; \
    chmod 0755 /usr/local/bin/postman-entrypoint /usr/local/bin/postman-healthcheck; \
    printf '%s\n' 'TTP{postman_user_c7d2a9f4}' > /home/Matt/user.txt; \
    chown Matt:Matt /home/Matt/user.txt; \
    chmod 0640 /home/Matt/user.txt; \
    printf '%s\n' 'TTP{postman_root_9b1e6c38}' > /root/root.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    echo "postman" > /etc/hostname; \
    apache2ctl -t; \
    sshd -t

EXPOSE 22 80 6379 10000

HEALTHCHECK --interval=15s --timeout=8s --start-period=25s --retries=3 CMD ["/usr/local/bin/postman-healthcheck"]

ENTRYPOINT ["/usr/local/bin/postman-entrypoint"]
