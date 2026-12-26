# syntax=docker/dockerfile:1.7
FROM debian:bullseye-slim AS pilgrimage-source
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://archive.debian.org/debian bullseye main' \
      'deb [check-valid-until=no] http://archive.debian.org/debian-security bullseye-security main' \
      > /etc/apt/sources.list; \
    apt-get -o Acquire::Check-Valid-Until=false update; \
    apt-get install -y --no-install-recommends git ca-certificates; \
    rm -rf /var/lib/apt/lists/*
RUN set -eux; \
    git init /src; \
    git -C /src remote add origin https://github.com/ch3rv35CTF/pilgrimage.git; \
    git -C /src fetch --depth=1 origin e1a40beebc7035212efdcb15476f9c994e3634a7; \
    git -C /src checkout -B master FETCH_HEAD; \
    test "$(git -C /src rev-parse HEAD)" = "e1a40beebc7035212efdcb15476f9c994e3634a7"; \
    git -C /src remote remove origin; \
    sed -i 's@http://pilgrimage[.]htb/@http://pilgrimage.ttp/@g' /src/index.php; \
    sed -i 's@/var/www/pilgrimage[.]htb/@/var/www/pilgrimage.ttp/@g' /src/index.php; \
    ! grep -Fq '/var/www/pilgrimage.htb/' /src/index.php; \
    sed -i 's@header("Location: /?message=Image shrink failed\&status=fail");@error_log("Bulletproof upload rejected: " . $image->getError()); header("Location: /?message=Image shrink failed\&status=fail");@' /src/index.php; \
    git -C /src config user.name "TTP Lab Builder"; \
    git -C /src config user.email "labs@trytopwn.com"; \
    git -C /src add index.php; \
    git -C /src commit -m "Adapt public hostname and add server-side upload diagnostics"; \
    git -C /src gc --prune=now; \
    git -C /src update-server-info

FROM debian:bullseye-slim
ENV DEBIAN_FRONTEND=noninteractive APPIMAGE_EXTRACT_AND_RUN=1
RUN set -eux; \
    rm -f /etc/apt/sources.list.d/*; \
    printf '%s\n' \
      'deb [check-valid-until=no] http://archive.debian.org/debian bullseye main' \
      'deb [check-valid-until=no] http://archive.debian.org/debian-security bullseye-security main' \
      > /etc/apt/sources.list; \
    apt-get -o Acquire::Check-Valid-Until=false update; \
    apt-get install -y --no-install-recommends \
      nginx php7.4-fpm php7.4-cli php7.4-sqlite3 php7.4-exif sqlite3 \
      openssh-server inotify-tools supervisor acl \
      python3 python3-setuptools python3-magic libmagic1 libfuse2 \
      libharfbuzz0b libfribidi0 \
      git ca-certificates curl procps iproute2; \
    git init /tmp/binwalk; \
    git -C /tmp/binwalk remote add origin https://github.com/ReFirmLabs/binwalk.git; \
    git -C /tmp/binwalk fetch --depth=1 origin 0499019337796d69d37939a2e0e8b8d5a055ed21; \
    git -C /tmp/binwalk checkout -B ttp-binwalk-2.3.2 FETCH_HEAD; \
    test "$(git -C /tmp/binwalk rev-parse HEAD)" = "0499019337796d69d37939a2e0e8b8d5a055ed21"; \
    cd /tmp/binwalk; \
    python3 setup.py install; \
    cd /; \
    rm -rf /tmp/binwalk; \
    apt-get purge -y git; \
    apt-get autoremove -y; \
    rm -rf /var/lib/apt/lists/* /root/.cache; \
    useradd --create-home --uid 1000 --shell /bin/bash emily; \
    mkdir -p /run/php /run/sshd /run/supervisor /var/log/supervisor /var/db; \
    touch /var/log/pilgrimage-php.log /var/log/pilgrimage-binwalk.log; \
    chown root:root /var/log/pilgrimage-binwalk.log; \
    chmod 0600 /var/log/pilgrimage-binwalk.log; \
    chown www-data:www-data /var/log/pilgrimage-php.log; \
    chmod 0640 /var/log/pilgrimage-php.log; \
    mkdir -p \
      /var/www/pilgrimage.ttp/tmp /var/www/pilgrimage.ttp/shrunk \
      /opt/pilgrimage/flags /root/.ssh; \
    chmod 0700 /root/.ssh; \
    chmod 0755 /var/www /var/www/pilgrimage.ttp; \
    chmod 0750 /var/www/pilgrimage.ttp/tmp; \
    chmod 0775 /var/www/pilgrimage.ttp/shrunk; \
    rm -f /etc/nginx/sites-enabled/default; \
    php -v | grep -q '^PHP 7[.]4[.]'; \
    binwalk --help >/dev/null
COPY --from=pilgrimage-source /src/ /var/www/pilgrimage.ttp/
COPY config/nginx.conf /etc/nginx/sites-available/pilgrimage
COPY config/php-fpm-pool.conf /etc/php/7.4/fpm/pool.d/www.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/pilgrimage.conf
COPY schema.sql /opt/pilgrimage/schema.sql
COPY flags/user.txt /opt/pilgrimage/flags/user.txt
COPY flags/root.txt /opt/pilgrimage/flags/root.txt
COPY scripts/entrypoint.sh /usr/local/sbin/pilgrimage-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/pilgrimage-healthcheck
COPY scripts/malwarescan.sh /usr/sbin/malwarescan.sh
RUN set -eux; \
    ln -s /etc/nginx/sites-available/pilgrimage /etc/nginx/sites-enabled/pilgrimage; \
    chown -R www-data:www-data /var/www/pilgrimage.ttp; \
    find /var/www/pilgrimage.ttp -type d -exec chmod 0755 {} \;; \
    find /var/www/pilgrimage.ttp -type f -exec chmod 0644 {} \;; \
    chmod 0755 /var/www/pilgrimage.ttp/magick; \
    chown root:root /var/www/pilgrimage.ttp/magick; \
    chown root:root /var/www/pilgrimage.ttp/.git; \
    chmod -R a+rX /var/www/pilgrimage.ttp/.git; \
    chown www-data:www-data /var/www/pilgrimage.ttp/tmp /var/www/pilgrimage.ttp/shrunk; \
    chmod 0750 /var/www/pilgrimage.ttp/tmp; \
    chown www-data:emily /var/www/pilgrimage.ttp/shrunk; \
    chmod 2775 /var/www/pilgrimage.ttp/shrunk; \
    sqlite3 /var/db/pilgrimage < /opt/pilgrimage/schema.sql; \
    chown www-data:www-data /var/db/pilgrimage; \
    chmod 0640 /var/db/pilgrimage; \
    chown root:root /usr/sbin/malwarescan.sh /usr/local/sbin/pilgrimage-entrypoint /usr/local/sbin/pilgrimage-healthcheck; \
    chmod 0755 /usr/sbin/malwarescan.sh; \
    chmod 0755 /usr/local/sbin/pilgrimage-entrypoint /usr/local/sbin/pilgrimage-healthcheck; \
    printf '%s\n' 'emily:abigchonkyboi123' | chpasswd; \
    cd /tmp; \
    /var/www/pilgrimage.ttp/magick --appimage-extract >/dev/null; \
    if ldd /tmp/squashfs-root/usr/bin/magick | grep -q 'not found'; then ldd /tmp/squashfs-root/usr/bin/magick; exit 1; fi; \
    rm -rf /tmp/squashfs-root; \
    cd /; \
    APPIMAGE_EXTRACT_AND_RUN=1 /var/www/pilgrimage.ttp/magick -version | grep -F 'ImageMagick 7.1.0-49 beta'; \
    test -x /usr/local/bin/binwalk; \
    php -r 'exit(function_exists("exif_imagetype") && function_exists("mime_content_type") ? 0 : 1);'; \
    php-fpm7.4 -i | grep -qi 'exif support => enabled'; \
    php -l /var/www/pilgrimage.ttp/index.php; \
    nginx -t; \
    php-fpm7.4 -t
EXPOSE 22/tcp 80/tcp
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=15s --timeout=6s --start-period=35s --retries=3 CMD ["/usr/local/sbin/pilgrimage-healthcheck"]
ENTRYPOINT ["/usr/local/sbin/pilgrimage-entrypoint"]
