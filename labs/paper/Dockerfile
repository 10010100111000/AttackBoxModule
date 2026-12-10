FROM node:12.22.12-buster-slim@sha256:680bdb99eb94b7bf4329247557da66db03cf584bb6f273a8de823ff1b588c3b6 AS build

ARG ROCKET_CHAT_VERSION=3.18.2
ARG MONGO_ARCHIVE=mongodb-linux-x86_64-ubuntu1804-4.0.28.tgz

RUN printf '%s\n' 'deb http://archive.debian.org/debian buster main' > /etc/apt/sources.list \
    && printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99archive \
    && apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl python make g++ \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /opt/rocketchat \
    && curl -fsSL --retry 5 --retry-delay 3 --connect-timeout 30 --max-time 600 \
       "https://releases.rocket.chat/$ROCKET_CHAT_VERSION/download" \
       -o /tmp/rocketchat.tar.gz \
    && tar -xzf /tmp/rocketchat.tar.gz -C /opt/rocketchat \
    && test -s /opt/rocketchat/bundle/main.js

WORKDIR /opt/rocketchat/bundle/programs/server
RUN timeout 300s npm install --production --unsafe-perm --no-audit --no-fund --fetch-timeout=120000 --fetch-retries=2 \
    && npm cache clean --force

COPY bot/package.json /opt/paper-bot/package.json
WORKDIR /opt/paper-bot

# The published Rocket.Chat SDK declares Asteroid as a GitHub shorthand
# dependency. Pin the upstream source archive and repack the real SDK/adapter
# packages with local tarball dependencies so the build does not depend on
# Git-over-SSH or silently substitute a fake chat implementation.
ARG ASTEROID_COMMIT=a76a53254e381f9487aa2a9be3d874c9a2df6552
RUN set -eux; \
    mkdir -p /tmp/paper-deps /opt/paper-deps/hubot-rocketchat /opt/paper-deps/sdk /opt/paper-deps/asteroid; \
    cd /tmp/paper-deps; \
    HUBOT_ADAPTER_ORIGINAL="$(npm pack hubot-rocketchat@2.0.0)"; \
    ROCKET_CHAT_SDK_ORIGINAL="$(npm pack @rocket.chat/sdk@0.2.9)"; \
    test -s "$HUBOT_ADAPTER_ORIGINAL"; \
    test -s "$ROCKET_CHAT_SDK_ORIGINAL"; \
    tar -xzf "$HUBOT_ADAPTER_ORIGINAL" --strip-components=1 -C /opt/paper-deps/hubot-rocketchat; \
    tar -xzf "$ROCKET_CHAT_SDK_ORIGINAL" --strip-components=1 -C /opt/paper-deps/sdk; \
    test "$(node -p "require('/opt/paper-deps/hubot-rocketchat/package.json').version")" = "2.0.0"; \
    test "$(node -p "require('/opt/paper-deps/sdk/package.json').version")" = "0.2.9"; \
    curl -fsSL --retry 5 --retry-delay 3 --connect-timeout 30 --max-time 600 \
      "https://codeload.github.com/RocketChat/asteroid/tar.gz/$ASTEROID_COMMIT" \
      -o /tmp/paper-deps/asteroid.tar.gz; \
    tar -xzf /tmp/paper-deps/asteroid.tar.gz --strip-components=1 -C /opt/paper-deps/asteroid; \
    test -s /opt/paper-deps/asteroid/dist/asteroid.node.js; \
    test "$(node -p "require('/opt/paper-deps/asteroid/package.json').version")" = "0.6.1"; \
    ASTEROID_TARBALL="$(npm pack /opt/paper-deps/asteroid)"; \
    test -s "$ASTEROID_TARBALL"; \
    ASTEROID_TARBALL="$ASTEROID_TARBALL" node -e 'const fs=require("fs"); const p="/opt/paper-deps/sdk/package.json"; const j=JSON.parse(fs.readFileSync(p)); j.dependencies=j.dependencies||{}; j.dependencies.asteroid="file:/tmp/paper-deps/"+process.env.ASTEROID_TARBALL; fs.writeFileSync(p,JSON.stringify(j,null,2)+"\n");'; \
    SDK_TARBALL="$(npm pack /opt/paper-deps/sdk)"; \
    test -s "$SDK_TARBALL"; \
    SDK_TARBALL="$SDK_TARBALL" node -e 'const fs=require("fs"); const p="/opt/paper-deps/hubot-rocketchat/package.json"; const j=JSON.parse(fs.readFileSync(p)); j.dependencies["@rocket.chat/sdk"]="file:/tmp/paper-deps/"+process.env.SDK_TARBALL; fs.writeFileSync(p,JSON.stringify(j,null,2)+"\n");'; \
    ADAPTER_TARBALL="$(npm pack /opt/paper-deps/hubot-rocketchat)"; \
    test -s "$ADAPTER_TARBALL"; \
    ADAPTER_TARBALL="$ADAPTER_TARBALL" node -e 'const fs=require("fs"); const p="/opt/paper-bot/package.json"; const j=JSON.parse(fs.readFileSync(p)); j.dependencies["hubot-rocketchat"]="file:/tmp/paper-deps/"+process.env.ADAPTER_TARBALL; fs.writeFileSync(p,JSON.stringify(j,null,2)+"\n");'; \
    cd /opt/paper-bot; \
    timeout 300s npm install --production --unsafe-perm --no-audit --no-fund --fetch-timeout=120000 --fetch-retries=2; \
    npm cache clean --force; \
    printf '%s\n' 'require("hubot"); require("hubot-rocketchat"); console.log("Pinned Hubot, Rocket.Chat SDK and Asteroid dependencies loaded.");' > /opt/paper-bot/dependency-check.js; \
    node /opt/paper-bot/dependency-check.js; \
    rm -f /opt/paper-bot/dependency-check.js; \
    rm -rf /tmp/paper-deps /opt/paper-deps

RUN curl -fsSL --retry 5 --retry-delay 3 --connect-timeout 30 --max-time 600 https://wordpress.org/wordpress-5.2.3.tar.gz \
      -o /tmp/wordpress-5.2.3.tar.gz \
    && tar -xzf /tmp/wordpress-5.2.3.tar.gz -C /opt \
    && curl -fsSL --retry 5 --retry-delay 3 --connect-timeout 30 --max-time 600 \
      https://github.com/wp-cli/wp-cli/releases/download/v2.7.1/wp-cli-2.7.1.phar \
      -o /opt/wp-cli.phar \
    && chmod 0755 /opt/wp-cli.phar

RUN curl -fsSL --retry 5 --retry-delay 3 --connect-timeout 30 --max-time 600 \
      "https://fastdl.mongodb.org/linux/$MONGO_ARCHIVE" \
      -o /tmp/mongodb.tgz \
    && mkdir -p /opt/mongodb \
    && tar -xzf /tmp/mongodb.tgz --strip-components=1 -C /opt/mongodb \
    && test -x /opt/mongodb/bin/mongod \
    && test -x /opt/mongodb/bin/mongo \
    && rm -f /tmp/*.tgz /tmp/*.tar.gz

FROM fscm/centos:8.5.2111@sha256:ecdeef030156b957125be43cc493a7ae640025a7d6924dda6cc0a69e8f16e375 AS target

RUN rm -f /etc/yum.repos.d/*.repo \
    && cat > /etc/yum.repos.d/CentOS-Vault.repo <<'EOF'
[BaseOS]
name=CentOS 8.5.2111 BaseOS
baseurl=https://vault.centos.org/8.5.2111/BaseOS/x86_64/os/
enabled=1
gpgcheck=0

[AppStream]
name=CentOS 8.5.2111 AppStream
baseurl=https://vault.centos.org/8.5.2111/AppStream/x86_64/os/
enabled=1
gpgcheck=0

[PowerTools]
name=CentOS 8.5.2111 PowerTools
baseurl=https://vault.centos.org/8.5.2111/PowerTools/x86_64/os/
enabled=1
gpgcheck=0

[extras]
name=CentOS 8.5.2111 Extras
baseurl=https://vault.centos.org/8.5.2111/extras/x86_64/os/
enabled=1
gpgcheck=0
EOF
RUN dnf -y --setopt=timeout=30 --setopt=retries=3 module enable php:7.2 mariadb:10.3 \
    && dnf -y --setopt=timeout=30 --setopt=retries=3 install --setopt=install_weak_deps=False \
       httpd mod_ssl php php-fpm php-mysqlnd php-xml php-mbstring php-gd php-opcache \
       mariadb-server openssh-server openssh-clients sudo \
       dbus-daemon dbus-tools accountsservice \
       curl jq openssl tar gzip unzip procps-ng iproute findutils shadow-utils util-linux \
       ca-certificates which hostname python3 libcurl openssl-libs snappy zlib xz-libs libstdc++ \
    && dnf clean all \
    && rm -rf /var/cache/dnf /var/tmp/*

RUN command -v runuser >/dev/null

# This image is not booted by systemd. Keep the real AccountsService D-Bus
# implementation, but let dbus-daemon launch its Exec command directly.
RUN set -eux; \
    service_file=/usr/share/dbus-1/system-services/org.freedesktop.Accounts.service; \
    test -f "$service_file"; \
    grep -q "^Exec=" "$service_file"; \
    sed -i "/^SystemdService=/d" "$service_file"; \
    for pam_file in /etc/pam.d/runuser /etc/pam.d/runuser-l; do \
      if [ -f "$pam_file" ]; then sed -i "/pam_systemd.so/d" "$pam_file"; fi; \
    done; \
    for module_file in /etc/httpd/conf.modules.d/*.conf; do \
      if grep -q "LoadModule systemd_module" "$module_file"; then \
        sed -i "/LoadModule systemd_module/s/^/#/" "$module_file"; \
      fi; \
    done

RUN curl -fsSL --retry 5 --connect-timeout 30 --max-time 600 \
      https://vault.centos.org/8.4.2105/BaseOS/x86_64/os/Packages/polkit-0.115-11.el8.x86_64.rpm \
      -o /tmp/polkit-0.115-11.el8.x86_64.rpm \
    && curl -fsSL --retry 5 --connect-timeout 30 --max-time 600 \
      https://vault.centos.org/8.4.2105/BaseOS/x86_64/os/Packages/polkit-libs-0.115-11.el8.x86_64.rpm \
      -o /tmp/polkit-libs-0.115-11.el8.x86_64.rpm \
    && rpm -Uvh --oldpackage \
       /tmp/polkit-libs-0.115-11.el8.x86_64.rpm \
       /tmp/polkit-0.115-11.el8.x86_64.rpm \
    && rpm -q --qf '%{VERSION}-%{RELEASE}\n' polkit | grep -Fx '0.115-11.el8' \
    && rm -f /tmp/polkit-*.rpm

RUN useradd -m -s /bin/bash dwight \
    && echo 'dwight:Queenofblad3s!23' | chpasswd \
    && useradd -r -m -d /home/rocketchat -s /sbin/nologin rocketchat \
    && useradd -r -d /var/lib/mongodb -s /sbin/nologin mongod \
    && chmod 0751 /home/dwight \
    && mkdir -p /home/dwight/hubot /home/dwight/sales/sale /home/dwight/sales/sale_2 \
       /var/www/default /var/lib/mysql /var/lib/mongodb /var/log/mongodb \
       /var/lib/paper /var/lib/rocketchat /run/dbus /run/sshd /opt/paper \
    && printf 'Portfolio\n----------\n- Bill\n- Served the country in war\n- Family built the country\n- purchased paper worth a million dollars\n- will probably fire me.\n' \
       > /home/dwight/sales/sale/portfolio.txt \
    && printf 'Portfolio\n----------\n- Christian\n- Still no idea how Michael made the sale!\n- Need further clarifications.\n' \
       > /home/dwight/sales/sale_2/portfolio.txt \
    && chown -R dwight:rocketchat /home/dwight/sales \
    && chmod 0750 /home/dwight/sales /home/dwight/sales/sale /home/dwight/sales/sale_2 \
    && mkdir -p /home/dwight/.ssh \
    && chown dwight:dwight /home/dwight/.ssh \
    && chmod 0700 /home/dwight/.ssh \
    && visudo -c

COPY --from=build /usr/local/bin/node /usr/local/bin/node
COPY --from=build /opt/rocketchat/bundle /opt/rocketchat/bundle
COPY --from=build /opt/paper-bot /home/dwight/hubot
COPY --from=build /opt/wordpress /var/www/office.paper
COPY --from=build /opt/wp-cli.phar /usr/local/bin/wp
COPY --from=build /opt/mongodb/bin/mongod /usr/local/bin/mongod
COPY --from=build /opt/mongodb/bin/mongo /usr/local/bin/mongo

COPY bot/.env /home/dwight/hubot/.env
COPY apache/00-default.conf /etc/httpd/conf.d/00-default.conf
COPY apache/10-office-paper.conf /etc/httpd/conf.d/10-office-paper.conf
COPY apache/20-chat-office-paper.conf /etc/httpd/conf.d/20-chat-office-paper.conf
COPY apache/default.html /var/www/default/index.html
COPY sshd_config /etc/ssh/sshd_config
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
COPY healthcheck.sh /usr/local/bin/healthcheck.sh
COPY bootstrap-rocketchat.sh /usr/local/bin/bootstrap-rocketchat.sh
COPY flags/user.txt /home/dwight/user.txt
COPY flags/root.txt /root/root.txt

RUN mkdir -p /var/lib/rocketchat/uploads \
    && chown -R rocketchat:rocketchat /opt/rocketchat /var/lib/rocketchat /home/rocketchat \
    && chown -R root:rocketchat /home/dwight/hubot \
    && chown dwight:rocketchat /home/dwight/hubot/.env \
    && chmod 0750 /home/dwight/hubot \
    && chmod 0640 /home/dwight/hubot/.env \
    && chmod -R a+rX /home/dwight/hubot/node_modules \
    && chown dwight:dwight /home/dwight/user.txt \
    && chmod 0400 /home/dwight/user.txt \
    && chown root:root /root/root.txt \
    && chmod 0400 /root/root.txt \
    && chown mysql:mysql /var/lib/mysql \
    && chown mongod:mongod /var/lib/mongodb /var/log/mongodb \
    && chown -R apache:apache /var/www/office.paper \
    && chmod 0755 /usr/local/bin/entrypoint.sh /usr/local/bin/healthcheck.sh /usr/local/bin/bootstrap-rocketchat.sh \
    && rm -f /etc/httpd/conf.d/ssl.conf /etc/httpd/conf.d/welcome.conf \
    && openssl req -x509 -nodes -newkey rsa:2048 -days 3650 \
       -keyout /etc/pki/tls/private/paper.key \
       -out /etc/pki/tls/certs/paper.crt \
       -subj '/CN=localhost.localdomain/O=Unspecified/C=US' \
    && ldd /usr/local/bin/node \
    && ldd /usr/local/bin/mongod | (! grep -q 'not found') \
    && httpd -t \
    && ssh-keygen -A

EXPOSE 22 80 443

HEALTHCHECK --interval=20s --timeout=10s --start-period=360s --retries=12 \
  CMD ["/usr/local/bin/healthcheck.sh"]

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
 | head -n 1)"; \
    test -n "$service_file"; \
    grep -q '^Exec=' "$service_file"; \
    sed -i '/^SystemdService=/d' "$service_file"; \
    for pam_file in /etc/pam.d/runuser /etc/pam.d/runuser-l; do \
      if [ -f "$pam_file" ]; then sed -i '/pam_systemd\\.so/d' "$pam_file"; fi; \
    done; \
    for module_file in /etc/httpd/conf.modules.d/*.conf; do \
      if grep -q 'LoadModule systemd_module' "$module_file"; then \
        sed -i '/LoadModule systemd_module/s/^/#/' "$module_file"; \
      fi; \
    done


RUN curl -fsSL --retry 5 --connect-timeout 30 --max-time 600 \
      https://vault.centos.org/8.4.2105/BaseOS/x86_64/os/Packages/polkit-0.115-11.el8.x86_64.rpm \
      -o /tmp/polkit-0.115-11.el8.x86_64.rpm \
    && curl -fsSL --retry 5 --connect-timeout 30 --max-time 600 \
      https://vault.centos.org/8.4.2105/BaseOS/x86_64/os/Packages/polkit-libs-0.115-11.el8.x86_64.rpm \
      -o /tmp/polkit-libs-0.115-11.el8.x86_64.rpm \
    && rpm -Uvh --oldpackage \
       /tmp/polkit-libs-0.115-11.el8.x86_64.rpm \
       /tmp/polkit-0.115-11.el8.x86_64.rpm \
    && rpm -q --qf '%{VERSION}-%{RELEASE}\n' polkit | grep -Fx '0.115-11.el8' \
    && rm -f /tmp/polkit-*.rpm

RUN useradd -m -s /bin/bash dwight \
    && echo 'dwight:Queenofblad3s!23' | chpasswd \
    && useradd -r -m -d /home/rocketchat -s /sbin/nologin rocketchat \
    && useradd -r -d /var/lib/mongodb -s /sbin/nologin mongod \
    && chmod 0751 /home/dwight \
    && mkdir -p /home/dwight/hubot /home/dwight/sales/sale /home/dwight/sales/sale_2 \
       /var/www/default /var/lib/mysql /var/lib/mongodb /var/log/mongodb \
       /var/lib/paper /var/lib/rocketchat /run/dbus /run/sshd /opt/paper \
    && printf 'Portfolio\n----------\n- Bill\n- Served the country in war\n- Family built the country\n- purchased paper worth a million dollars\n- will probably fire me.\n' \
       > /home/dwight/sales/sale/portfolio.txt \
    && printf 'Portfolio\n----------\n- Christian\n- Still no idea how Michael made the sale!\n- Need further clarifications.\n' \
       > /home/dwight/sales/sale_2/portfolio.txt \
    && chown -R dwight:rocketchat /home/dwight/sales \
    && chmod 0750 /home/dwight/sales /home/dwight/sales/sale /home/dwight/sales/sale_2 \
    && mkdir -p /home/dwight/.ssh \
    && chown dwight:dwight /home/dwight/.ssh \
    && chmod 0700 /home/dwight/.ssh \
    && visudo -c

COPY --from=build /usr/local/bin/node /usr/local/bin/node
COPY --from=build /opt/rocketchat/bundle /opt/rocketchat/bundle
COPY --from=build /opt/paper-bot /home/dwight/hubot
COPY --from=build /opt/wordpress /var/www/office.paper
COPY --from=build /opt/wp-cli.phar /usr/local/bin/wp
COPY --from=build /opt/mongodb/bin/mongod /usr/local/bin/mongod
COPY --from=build /opt/mongodb/bin/mongo /usr/local/bin/mongo

COPY bot/.env /home/dwight/hubot/.env
COPY apache/00-default.conf /etc/httpd/conf.d/00-default.conf
COPY apache/10-office-paper.conf /etc/httpd/conf.d/10-office-paper.conf
COPY apache/20-chat-office-paper.conf /etc/httpd/conf.d/20-chat-office-paper.conf
COPY apache/default.html /var/www/default/index.html
COPY sshd_config /etc/ssh/sshd_config
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
COPY healthcheck.sh /usr/local/bin/healthcheck.sh
COPY bootstrap-rocketchat.sh /usr/local/bin/bootstrap-rocketchat.sh
COPY flags/user.txt /home/dwight/user.txt
COPY flags/root.txt /root/root.txt

RUN mkdir -p /var/lib/rocketchat/uploads \
    && chown -R rocketchat:rocketchat /opt/rocketchat /var/lib/rocketchat /home/rocketchat \
    && chown -R root:rocketchat /home/dwight/hubot \
    && chown dwight:rocketchat /home/dwight/hubot/.env \
    && chmod 0750 /home/dwight/hubot \
    && chmod 0640 /home/dwight/hubot/.env \
    && chmod -R a+rX /home/dwight/hubot/node_modules \
    && chown dwight:dwight /home/dwight/user.txt \
    && chmod 0400 /home/dwight/user.txt \
    && chown root:root /root/root.txt \
    && chmod 0400 /root/root.txt \
    && chown mysql:mysql /var/lib/mysql \
    && chown mongod:mongod /var/lib/mongodb /var/log/mongodb \
    && chown -R apache:apache /var/www/office.paper \
    && chmod 0755 /usr/local/bin/entrypoint.sh /usr/local/bin/healthcheck.sh /usr/local/bin/bootstrap-rocketchat.sh \
    && rm -f /etc/httpd/conf.d/ssl.conf /etc/httpd/conf.d/welcome.conf \
    && openssl req -x509 -nodes -newkey rsa:2048 -days 3650 \
       -keyout /etc/pki/tls/private/paper.key \
       -out /etc/pki/tls/certs/paper.crt \
       -subj '/CN=localhost.localdomain/O=Unspecified/C=US' \
    && ldd /usr/local/bin/node \
    && ldd /usr/local/bin/mongod | (! grep -q 'not found') \
    && httpd -t \
    && ssh-keygen -A

EXPOSE 22 80 443

HEALTHCHECK --interval=20s --timeout=10s --start-period=360s --retries=12 \
  CMD ["/usr/local/bin/healthcheck.sh"]

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
