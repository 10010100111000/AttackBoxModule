# syntax=docker/dockerfile:1.7
FROM ubuntu:18.04 AS netutils-builder

ENV DEBIAN_FRONTEND=noninteractive
RUN set -eux; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    apt-get install -y --no-install-recommends openjdk-8-jdk-headless; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY netutils/NetUtils.java /build/NetUtils.java
RUN javac NetUtils.java && jar cfe /tmp/netutils.jar NetUtils NetUtils.class

# Verify that the two menu choices preserve the original downloader split:
# FTP uses wget; HTTP uses Axel. Fake binaries keep this check network-free.
RUN set -eux; \
    mkdir -p /tmp/netutils-test-bin; \
    printf '%b' '#!/bin/sh\nprintf "wget %s\\n" "$*" >> "$NETUTILS_CALL_LOG"\n' > /tmp/netutils-test-bin/wget; \
    printf '%b' '#!/bin/sh\nprintf "axel %s\\n" "$*" >> "$NETUTILS_CALL_LOG"\n' > /tmp/netutils-test-bin/axel; \
    chmod +x /tmp/netutils-test-bin/wget /tmp/netutils-test-bin/axel; \
    : > /tmp/netutils-call.log; \
    printf '%b' '0\n10.10.14.12/id_rsa.pub\n1\nhttp://10.10.14.12/\n2\n' | \
      env PATH="/tmp/netutils-test-bin:$PATH" NETUTILS_CALL_LOG=/tmp/netutils-call.log java -jar /tmp/netutils.jar; \
    grep -Fx 'wget ftp://10.10.14.12/id_rsa.pub' /tmp/netutils-call.log; \
    grep -Fx 'axel http://10.10.14.12/' /tmp/netutils-call.log; \
    rm -rf /tmp/netutils-test-bin /tmp/netutils-call.log

FROM ubuntu:18.04 AS timing-base

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8

RUN set -eux; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    echo 'mysql-server-5.7 mysql-server/root_password password 4_V3Ry_l0000n9_p422w0rd' | debconf-set-selections; \
    echo 'mysql-server-5.7 mysql-server/root_password_again password 4_V3Ry_l0000n9_p422w0rd' | debconf-set-selections; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
    apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php7.2 php7.2-cli php7.2-mysql \
      mysql-server-5.7 openssh-server sudo supervisor \
      axel wget openjdk-8-jre-headless git zip unzip curl ca-certificates iproute2; \
    rm -f /usr/sbin/policy-rc.d; \
    rm -rf /var/lib/apt/lists/*; \
    a2enmod rewrite; \
    mkdir -p /run/sshd /run/mysqld /var/log/supervisor /opt/timing /var/www/html

RUN command -v wget >/dev/null && command -v axel >/dev/null

FROM timing-base AS final

RUN rm -f /var/www/html/index.html
COPY app/ /var/www/html/

RUN set -eux; \\
    grep -q 'Bootstrap v3.4.1' /var/www/html/css/bootstrap.min.css; \\
    grep -q 'jQuery v3.5.1' /var/www/html/js/jquery.min.js; \\
    grep -q 'Bootstrap v3.4.1' /var/www/html/js/bootstrap.min.js; \\
    test -s /var/www/html/images/background.jpg; \\
    test -s /var/www/html/footer.php
COPY scripts/ /opt/timing/scripts/
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/mysql.cnf /etc/mysql/mysql.conf.d/zz-timing.cnf
COPY --from=netutils-builder /tmp/netutils.jar /root/netutils.jar

RUN --mount=type=bind,source=flags/user.txt,target=/tmp/timing-user.txt,ro \
    --mount=type=bind,source=flags/root.txt,target=/tmp/timing-root.txt,ro \
    --mount=type=bind,source=flags/www_data.txt,target=/tmp/timing-www-data.txt,ro \
    set -eux; \
    useradd --create-home --home-dir /home/aaron --shell /bin/bash aaron; \
    usermod --password '$6$xcoRJJ9iSSZlCeYu$oxtd/oVPj.PCS4YJrGR5H3qQAzn3X95qYoTCK797Xg0eYFZKjUSXVjmuC18XadgitON7ARRtw8fdXJp/OVG870' aaron; \
    chmod 0751 /home/aaron; \
    install -o aaron -g aaron -m 0400 /tmp/timing-user.txt /home/aaron/user.txt; \
    install -o root -g root -m 0600 /tmp/timing-root.txt /root/root.txt; \
    install -d -o root -g root -m 0700 /root/.ssh; \
    chmod 0600 /root/netutils.jar; \
    install -o root -g root -m 0755 /opt/timing/scripts/netutils.sh /usr/bin/netutils; \
    printf 'aaron ALL=(root) NOPASSWD: /usr/bin/netutils\n' > /etc/sudoers.d/timing-aaron; \
    chmod 0440 /etc/sudoers.d/timing-aaron; \
    visudo -cf /etc/sudoers.d/timing-aaron; \
    install -d -o www-data -g www-data -m 0700 /var/www/.private; \
    install -o www-data -g www-data -m 0400 /tmp/timing-www-data.txt /var/www/.private/www_data.flag; \
    chown -R root:root /var/www/html; \
    chown -R www-data:www-data /var/www/html/images/uploads; \
    chmod +x /opt/timing/scripts/entrypoint.sh /opt/timing/scripts/healthcheck.sh

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/opt/timing/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/timing/scripts/entrypoint.sh"]
