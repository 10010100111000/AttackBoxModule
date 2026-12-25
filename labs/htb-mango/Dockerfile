FROM ubuntu:18.04

ENV DEBIAN_FRONTEND=noninteractive
ENV COMPOSER_ALLOW_SUPERUSER=1
ENV COMPOSER_HOME=/tmp/composer

COPY app/staging/composer.json /var/www/staging/composer.json

# Bootstrap trusted HTTPS before downloading the archived MongoDB packages.
RUN apt-get update -o Acquire::Retries=3 -o Acquire::http::Timeout=30 \
 && apt-get install -o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -y --no-install-recommends ca-certificates wget \
 && update-ca-certificates \
 && wget -q --timeout=30 --tries=3 -O /tmp/mongodb-org-server.deb https://repo.mongodb.org/apt/ubuntu/dists/bionic/mongodb-org/4.0/multiverse/binary-amd64/mongodb-org-server_4.0.12_amd64.deb \
 && wget -q --timeout=30 --tries=3 -O /tmp/mongodb-org-shell.deb https://repo.mongodb.org/apt/ubuntu/dists/bionic/mongodb-org/4.0/multiverse/binary-amd64/mongodb-org-shell_4.0.12_amd64.deb \
 && test "$(dpkg-deb -f /tmp/mongodb-org-server.deb Version)" = "4.0.12" \
 && test "$(dpkg-deb -f /tmp/mongodb-org-shell.deb Version)" = "4.0.12" \
 && test "$(sha256sum /tmp/mongodb-org-server.deb | cut -d' ' -f1)" = "fc027075f993a4be55c18827c556ff790f82833a45c0a596990ee9101efd9587" \
 && test "$(sha256sum /tmp/mongodb-org-shell.deb | cut -d' ' -f1)" = "305ab2a694e49e828bb9c5e1f547fbe67236ae8f41e1db5847c1209c73c1ca46" \
 && apt-get update -o Acquire::Retries=3 -o Acquire::http::Timeout=30 \
 && apt-get install -o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -y --no-install-recommends \
      apache2 \
      libapache2-mod-php7.2 \
      php7.2-cli \
      php7.2-zip \
      unzip \
      openssh-server \
      openjdk-11-jre-headless=11.0.19+7~us1-0ubuntu1~18.04.1 \
      libssl1.1 \
      libsasl2-2 \
      util-linux \
      openssl \
      /tmp/mongodb-org-server.deb \
      /tmp/mongodb-org-shell.deb \
 && wget -q --timeout=30 --tries=3 -O /usr/local/bin/composer https://getcomposer.org/download/2.2.24/composer.phar \
 && chmod 0755 /usr/local/bin/composer \
 && rm -f /tmp/mongodb-org-server.deb /tmp/mongodb-org-shell.deb \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY build/php/ubuntu18.04-amd64/php7.2-api-20170718/mongodb.so /usr/lib/php/20170718/mongodb.so

RUN set -eux; \
    echo 'extension=mongodb.so' > /etc/php/7.2/mods-available/mongodb.ini; \
    phpenmod mongodb; \
    test "$(php7.2 -r 'echo phpversion("mongodb");')" = "1.6.0"; \
    test "$(sha256sum /usr/lib/php/20170718/mongodb.so | cut -d' ' -f1)" = "71800c469298631a705a4ca05dab54abc4cdbd30bbacd94d513ed1f6305c9a9b"

RUN cd /var/www/staging \
 && COMPOSER_PROCESS_TIMEOUT=120 timeout 180s composer install --no-dev --prefer-dist --no-interaction --no-progress \
 && php -r '$data=json_decode(file_get_contents("vendor/composer/installed.json"), true); $packages=$data["packages"] ?? $data; $expected=["alcaeus/mongo-php-adapter"=>["1.1.9","93b81ebef1b3a4d3ceb72f13a35057fe08a5048f"],"mongodb/mongodb"=>["1.5.1","32cfb9bbd0bc60a5a13ca9eab7e4803226a5d4a7"],"psr/log"=>["1.1.0","6c001f1daafa3a3ac1d8ff69ee4db8e799a654dd"]]; foreach($expected as $name=>$pin){$found=null;foreach($packages as $package){if(($package["name"] ?? "")===$name){$found=$package;break;}}if($found===null || ($found["version"] ?? "")!==$pin[0] || ($found["source"]["reference"] ?? "")!==$pin[1]){fwrite(STDERR,"Unexpected Composer package pin: ".$name);exit(1);}}' \
 && test -f /var/www/staging/vendor/alcaeus/mongo-php-adapter/lib/Mongo/Mongo.php \
 && apt-get purge -y php7.2-zip unzip \
 && apt-get autoremove -y --purge \
 && rm -f /usr/local/bin/composer \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /tmp/composer

RUN groupadd --gid 1000 mango \
 && groupadd --gid 1001 admin \
 && sed -ri 's/^UID_MAX[[:space:]]+.*/UID_MAX 4294967295/' /etc/login.defs \
 && sed -ri 's/^GID_MAX[[:space:]]+.*/GID_MAX 4294967295/' /etc/login.defs \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/mango --shell /bin/bash mango \
 && useradd --uid 4000000000 --gid 1001 --groups 1001 --create-home --home-dir /home/admin --shell /bin/sh admin \
 && printf '%s\n' 'mango:h3mXK8RhU~f{]f5H' 'admin:t9KcS3>!0B#2' | chpasswd \
 && install -d -o mango -g mango -m 0755 /home/mango \
 && install -d -o admin -g admin -m 0755 /home/admin \
 && install -d -o root -g root -m 0700 /root/.ssh \
 && install -d -o mongodb -g mongodb -m 0755 /var/log/mongodb /var/lib/mongodb \
 && install -d -o root -g root -m 0755 /run/sshd /run/apache2 /run/mongodb /var/www/html


COPY app/staging/ /var/www/staging/
COPY app/searchbase/ /var/www/live/
COPY config/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY config/001-staging-order.conf /etc/apache2/sites-available/001-staging-order.conf
COPY config/default-ssl.conf /etc/apache2/sites-available/default-ssl.conf
COPY config/mongod.conf /etc/mongod.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY database/seed.js /opt/mango/seed.js
COPY scripts/entrypoint.sh /usr/local/bin/mango-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/mango-healthcheck
COPY flags/user.txt /home/admin/user.txt
COPY flags/root.txt /root/root.txt
COPY tests/jjs-identity.js /tmp/mango-jjs-identity.js

RUN set -eux; \
    a2enmod ssl; \
    rm -f /var/www/html/index.html; \
    a2ensite 000-default 001-staging-order default-ssl; \
    openssl req -x509 -nodes -newkey rsa:2048 -days 3650 \
      -keyout /etc/ssl/private/apache.key \
      -out /etc/ssl/certs/apache.crt \
      -subj '/C=IN/O=Mango Prv Ltd./CN=staging-order.mango.ttp/emailAddress=admin@mango.ttp' \
      -addext 'subjectAltName=DNS:staging-order.mango.ttp,DNS:mango.ttp,DNS:m.ttp'; \
    openssl x509 -in /etc/ssl/certs/apache.crt -noout -ext subjectAltName | grep -q 'DNS:m.ttp'; \
    chmod 0600 /etc/ssl/private/apache.key; \
    ssh-keygen -A; \
    sshd -t -f /etc/ssh/sshd_config; \
    test "$(getent passwd admin | cut -d: -f3-4)" = "4000000000:1001"; \
    ln -s /dev/null /home/mango/.bash_history; \
    ln -s /dev/null /home/admin/.bash_history; \
    chown admin:admin /home/admin/user.txt; \
    chmod 0400 /home/admin/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0400 /root/root.txt; \
    test -x /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs; \
    test "$(dpkg-query -W -f='${Version}' openjdk-11-jre-headless)" = "11.0.19+7~us1-0ubuntu1~18.04.1"; \
    test "$(mongod --version | sed -n '1s/^db version v//p')" = "4.0.12"; \
    test "$(mongo --version | sed -n '1s/^MongoDB shell version v//p')" = "4.0.12"; \
    test "$(stat -c '%s' /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs)" = "10320"; \
    chown root:admin /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs; \
    chmod 6754 /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs; \
    timeout 30s runuser -u admin -- jjs -scripting /tmp/mango-jjs-identity.js > /tmp/mango-jjs-identity.out; \
    grep -qx 'euid=0' /tmp/mango-jjs-identity.out; \
    grep -qx 'ruid=4000000000' /tmp/mango-jjs-identity.out; \
    grep -qx 'egid=1001' /tmp/mango-jjs-identity.out; \
    grep -qx 'rgid=1001' /tmp/mango-jjs-identity.out; \
    groupadd --gid 2000 jjsprobe; \
    useradd --uid 2000 --gid 2000 --groups 1001 --no-create-home --shell /bin/sh jjsprobe; \
    timeout 30s runuser -u jjsprobe -- jjs -scripting /tmp/mango-jjs-identity.js > /tmp/mango-jjs-sgid.out; \
    grep -qx 'euid=0' /tmp/mango-jjs-sgid.out; \
    grep -qx 'ruid=2000' /tmp/mango-jjs-sgid.out; \
    grep -qx 'egid=1001' /tmp/mango-jjs-sgid.out; \
    grep -qx 'rgid=2000' /tmp/mango-jjs-sgid.out; \
    userdel jjsprobe; \
    groupdel jjsprobe; \
    chown -R root:root /var/www/live /var/www/staging; \
    find /var/www -type d -exec chmod 0755 {} +; \
    find /var/www -type f -exec chmod 0644 {} +; \
    chmod 0755 /usr/local/bin/mango-entrypoint /usr/local/bin/mango-healthcheck; \
    apache2ctl configtest; \
    php -l /var/www/staging/index.php; \
    php -l /var/www/staging/home.php; \
    php -l /var/www/live/index.php; \
    php -l /var/www/live/analytics.php; \
    test -s /var/www/live/assets/analytics.js; \
    ! grep -Eq 'cdn\\.flexmonster\\.com|codepen\\.key|codepen\\.io' /var/www/live/analytics.php /var/www/live/assets/analytics.js; \
    test -s /var/www/live/data/startup-density.json; \
    php -r '$d=json_decode(file_get_contents("/var/www/live/data/startup-density.json"), true); if (!is_array($d) || count($d["records"] ?? []) !== 50) exit(1); $v=[]; foreach ($d["records"] as $r) { if ($r["YEAR"] === "1978") $v[$r["STATES"]] = $r["Startup Density"]; } if (count($v) !== 10 || ($v["Arizona"] ?? null) !== 265.6 || ($v["Washington"] ?? null) !== 284.8) exit(1);'; \
    php -m | grep -qi mongodb; \
    test "$(php -r 'echo phpversion("mongodb");')" = "1.6.0"; \
    test -f /var/www/staging/vendor/autoload.php; \
    printf '%s\n' 'print("jjs-ready")' > /tmp/mango-jjs-smoke.js; \
    timeout 30s jjs -scripting /tmp/mango-jjs-smoke.js | grep -qx 'jjs-ready'; \
    rm -f /tmp/mango-jjs-smoke.js /tmp/mango-jjs-identity.js /tmp/mango-jjs-identity.out /tmp/mango-jjs-sgid.out

EXPOSE 22 80 443

HEALTHCHECK --interval=15s --timeout=10s --start-period=35s --retries=5 CMD ["/usr/local/bin/mango-healthcheck"]

CMD ["/usr/local/bin/mango-entrypoint"]
