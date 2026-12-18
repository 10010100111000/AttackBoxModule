# syntax=docker/dockerfile:1.7
# Guardian training lab: one Ubuntu target container. No host or Docker escape.
FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb AS native-build
ENV DEBIAN_FRONTEND=noninteractive
RUN set -eux; \
    for attempt in 1 2 3 4; do \
      rm -rf /var/lib/apt/lists/*; \
      if apt-get update && apt-get install -y --no-install-recommends ca-certificates curl xz-utils gcc libc6-dev libaio1 libnuma1 libtinfo5 libncurses5 libatomic1; then break; fi; \
      if [ "$attempt" -eq 4 ]; then exit 1; fi; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*
RUN set -eux; \
    curl -fSL --connect-timeout 20 --max-time 300 --retry 5 --retry-all-errors --retry-delay 5 --retry-max-time 300 https://cdn.mysql.com/archives/mysql-8.0/mysql-8.0.43-linux-glibc2.17-x86_64-minimal.tar.xz -o /tmp/mysql.tar.xz; \
    tar -xJf /tmp/mysql.tar.xz -C /opt; \
    mv /opt/mysql-8.0.43-linux-glibc2.17-x86_64-minimal /opt/mysql; \
    strip --strip-unneeded /opt/mysql/bin/mysqld /opt/mysql/bin/mysql /opt/mysql/bin/mysqladmin /opt/mysql/bin/mysqldump /opt/mysql/bin/my_print_defaults || true; \
    for library in /opt/mysql/lib/*.so* /opt/mysql/lib/private/*.so* /opt/mysql/lib/plugin/*.so*; do \
      [ -f "$library" ] && strip --strip-unneeded "$library" || true; \
    done; \
    rm -rf /opt/mysql/docs /opt/mysql/man /opt/mysql/include /opt/mysql/support-files /opt/mysql/share/doc /opt/mysql/share/man /opt/mysql/lib/pkgconfig /opt/mysql/lib/mecab; \
    find /opt/mysql -type f -name '*.a' -delete; \
    for file in /opt/mysql/bin/*; do \
      name="$(basename "$file")"; \
      case "$name" in mysqld|mysql|mysqladmin|mysqld_safe|mysqldump|my_print_defaults|resolveip|perror) ;; *) rm -f "$file" ;; esac; \
    done; \
    du -ah /opt/mysql | sort -rh | head -n 35; \
    /opt/mysql/bin/mysqld --version | grep -F '8.0.43'; \
    curl -fSL --connect-timeout 20 --max-time 300 --retry 5 --retry-all-errors --retry-delay 5 --retry-max-time 300 https://github.com/go-gitea/gitea/releases/download/v1.22.1/gitea-1.22.1-linux-amd64 -o /usr/local/bin/gitea; \
    strip --strip-all /usr/local/bin/gitea || true; \
    chmod 0755 /usr/local/bin/gitea; \
    /usr/local/bin/gitea --version | grep -F '1.22.1'
COPY scripts/safeapache2ctl.c /tmp/safeapache2ctl.c
RUN gcc -O2 -Wall -Wextra -Werror -fPIE -pie -fstack-protector-strong -D_FORTIFY_SOURCE=2 -Wl,-z,relro,-z,now -o /usr/local/bin/safeapache2ctl /tmp/safeapache2ctl.c

FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb AS php-build
ENV DEBIAN_FRONTEND=noninteractive COMPOSER_ALLOW_SUPERUSER=1
RUN set -eux; \
    for attempt in 1 2 3 4; do \
      rm -rf /var/lib/apt/lists/*; \
      if apt-get -o Acquire::Retries=3 update; then break; fi; \
      if [ "$attempt" -eq 4 ]; then exit 1; fi; \
      sleep 5; \
    done; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      ca-certificates composer git unzip \
      php8.1-cli php8.1-mysql php8.1-xml php8.1-zip php8.1-gd php8.1-mbstring; \
    rm -rf /var/lib/apt/lists/*
WORKDIR /build/portal
COPY app/portal/composer.json ./composer.json
COPY app/portal/composer.lock ./composer.lock
RUN composer validate --no-check-publish \
 && composer install --no-dev --prefer-dist --no-interaction --no-progress --optimize-autoloader \
 && composer show phpoffice/phpspreadsheet --format=json | php -r '$j=json_decode(stream_get_contents(STDIN),true); exit(($j["versions"][0] ?? "") === "3.7.0" ? 0 : 1);' \
 && composer show phpoffice/phpword --format=json | php -r '$j=json_decode(stream_get_contents(STDIN),true); exit(($j["versions"][0] ?? "") === "1.3.0" ? 0 : 1);' \
 && composer show psr/simple-cache --format=json | php -r '$j=json_decode(stream_get_contents(STDIN),true); exit(($j["versions"][0] ?? "") === "3.0.0" ? 0 : 1);' \
 && php -r 'require "vendor/autoload.php"; exit(interface_exists("Psr\\SimpleCache\\CacheInterface") && class_exists("PhpOffice\\PhpSpreadsheet\\Spreadsheet") && class_exists("PhpOffice\\PhpWord\\PhpWord") ? 0 : 1);'

FROM php-build AS php-vulnerable-control
COPY tests/phpspreadsheet-vulnerable-control.php /tmp/phpspreadsheet-vulnerable-control.php
RUN php /tmp/phpspreadsheet-vulnerable-control.php

# Release-control stage: prove the same XLSX navigation payload is escaped by 3.8.0.
FROM php-build AS php-patched-control
RUN composer require --no-interaction --no-progress --no-scripts --update-with-all-dependencies phpoffice/phpspreadsheet:3.8.0 \
 && composer show phpoffice/phpspreadsheet --format=json | php -r '$j=json_decode(stream_get_contents(STDIN),true); exit(($j["versions"][0] ?? "") === "3.8.0" ? 0 : 1);'
COPY tests/phpspreadsheet-control.php /tmp/phpspreadsheet-control.php
RUN php /tmp/phpspreadsheet-control.php

FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb AS browser-build
ENV DEBIAN_FRONTEND=noninteractive PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
RUN set -eux; \
    for attempt in 1 2 3 4; do \
      rm -rf /var/lib/apt/lists/*; \
      if apt-get -o Acquire::Retries=3 update; then break; fi; \
      if [ "$attempt" -eq 4 ]; then exit 1; fi; \
      sleep 5; \
    done; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends python3 python3-venv python3-pip binutils ca-certificates; \
    rm -rf /var/lib/apt/lists/*
RUN python3 -m venv --without-pip /opt/guardian-venv \
 && python3 -m pip install --no-cache-dir --target=/opt/guardian-venv/lib/python3.10/site-packages playwright==1.50.0 \
 && PYTHONPATH=/opt/guardian-venv/lib/python3.10/site-packages python3 -m playwright install --only-shell chromium \
 && find /opt/guardian-venv /opt/ms-playwright -type f \( -name node -o -name headless_shell \) -exec strip --strip-unneeded {} + \
 && find /opt/guardian-venv /opt/ms-playwright -type d -name __pycache__ -prune -exec rm -rf {} + \
 && find /opt/guardian-venv /opt/ms-playwright -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete \
 && rm -rf /opt/ms-playwright/ffmpeg-* \
 && du -sh /opt/guardian-venv /opt/ms-playwright \
 && du -ah /opt/guardian-venv /opt/ms-playwright | sort -rh | head -n 25

FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb AS runtime
ENV DEBIAN_FRONTEND=noninteractive \
    PATH=/usr/local/mysql/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright \
    PYTHONUNBUFFERED=1
RUN set -eux; \
    for attempt in 1 2 3 4; do \
      rm -rf /var/lib/apt/lists/*; \
      if apt-get -o Acquire::Retries=3 update; then break; fi; \
      if [ "$attempt" -eq 4 ]; then exit 1; fi; \
      sleep 5; \
    done; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      apache2=2.4.52-1ubuntu4.29 libapache2-mod-php8.1=8.1.2-1ubuntu2.29 \
      php8.1-cli=8.1.2-1ubuntu2.29 php8.1-mysql=8.1.2-1ubuntu2.29 php8.1-xml=8.1.2-1ubuntu2.29 \
      php8.1-zip=8.1.2-1ubuntu2.29 php8.1-gd=8.1.2-1ubuntu2.29 php8.1-mbstring=8.1.2-1ubuntu2.29 \
      openssh-server=1:8.9p1-3ubuntu0.18 sudo cron git curl ca-certificates tini procps \
      python3 python3-psutil \
      libaio1 libnuma1 libtinfo5 libncurses5 libatomic1 \
      libnss3 libatk1.0-0 libatk-bridge2.0-0 libatspi2.0-0 libx11-xcb1 libxcomposite1 libxdamage1 \
      libxfixes3 libxrandr2 libgbm1 libasound2 libxkbcommon0 libgtk-3-0 libdrm2 libxshmfence1 \
      libpango-1.0-0 libcairo2 libcups2 libdbus-1-3 libglib2.0-0 libfontconfig1 libfreetype6 \
      libharfbuzz0b libxext6 libxrender1 libxcb1 libxau6 libxdmcp6; \
    rm -rf /var/lib/apt/lists/*
COPY --from=native-build /opt/mysql /usr/local/mysql
COPY --from=native-build /usr/local/bin/gitea /usr/local/bin/gitea
COPY --from=native-build /usr/local/bin/safeapache2ctl /usr/local/bin/safeapache2ctl
COPY --from=php-build /build/portal/vendor /var/www/portal/vendor
COPY --from=php-build /build/portal/composer.lock /var/www/portal/composer.lock
COPY --from=browser-build /opt/guardian-venv /opt/guardian-venv
COPY --from=browser-build /opt/ms-playwright /opt/ms-playwright
COPY app/landing/ /var/www/guardian/
COPY app/portal/ /var/www/portal/
RUN php -r 'require "/var/www/portal/vendor/autoload.php"; exit(interface_exists("Psr\\SimpleCache\\CacheInterface") && class_exists("PhpOffice\\PhpSpreadsheet\\Spreadsheet") && class_exists("PhpOffice\\PhpWord\\PhpWord") ? 0 : 1);'
COPY bot/review.py /opt/guardian/bot/review.py
COPY tests/browser_frontend_review.py /opt/guardian/tests/browser_frontend_review.py
COPY config/apache/guardian.conf /etc/apache2/sites-available/guardian.conf
COPY config/mysql/guardian.cnf /etc/mysql/guardian.cnf
COPY config/gitea/app.ini /home/gitea/gitea/custom/conf/app.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers /etc/sudoers.d/guardian
COPY scripts/schema.sql /opt/guardian/schema.sql
COPY scripts/seed_gitea.py /opt/guardian/seed_gitea.py
COPY scripts/check_flags.py /opt/guardian/check_flags.py
COPY scripts/utilities/ /opt/scripts/utilities/
COPY scripts/entrypoint.sh /usr/local/sbin/guardian-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/guardian-healthcheck
COPY scripts/safeapache2ctl.c /usr/src/guardian/safeapache2ctl.c
COPY flags/ /opt/guardian/flags/
RUN set -eux; \
    chown -R root:root /opt/guardian/flags; \
    find /opt/guardian/flags -type d -exec chmod 0500 {} \;; \
    find /opt/guardian/flags -type f -exec chmod 0400 {} \;; \
    groupadd --system mysql; useradd --system --gid mysql --home-dir /nonexistent --shell /usr/sbin/nologin mysql; \
    groupadd --gid 1002 admins; \
    groupadd --gid 1000 jamil; useradd --uid 1000 --gid 1000 --groups admins --create-home --shell /bin/bash jamil; \
    groupadd --gid 1001 mark; useradd --uid 1001 --gid 1001 --groups admins --create-home --shell /bin/bash mark; \
    groupadd --gid 1003 sammy; useradd --uid 1002 --gid 1003 --create-home --shell /bin/bash sammy; \
    groupadd --system git; useradd --system --gid git --create-home --home-dir /home/gitea --shell /bin/bash gitea; \
    groupadd --system guardianbot; useradd --system --gid guardianbot --create-home --home-dir /home/guardianbot --shell /usr/sbin/nologin guardianbot; \
    printf 'jamil:copperhouse56\n' | chpasswd; \
    printf 'sammy:SammyLecturer2026!\n' | chpasswd; \
    printf 'mark:!\n' | chpasswd; \
    install -d -o mysql -g mysql -m 0750 /var/lib/mysql /run/mysql /var/log/mysql /var/lib/mysql-files; \
    install -d -o gitea -g git -m 0750 /home/gitea/gitea /home/gitea/data/gitea /home/gitea/data/git/repositories; \
    install -d -o mark -g mark -m 0775 /home/mark/confs; \
    install -d -o root -g admins -m 0770 /opt/scripts/utilities/utils; \
    install -d -o root -g root -m 0755 /opt/scripts /var/lib/guardian /run/sshd /run/apache2 /var/lock/apache2; \
    install -d -o www-data -g www-data -m 0750 /var/www/portal/attachment_uploads /var/lib/guardian; \
    install -d -o guardianbot -g guardianbot -m 0700 /run/guardian-bot /home/guardianbot; \
    chown -R root:root /var/www/portal /var/www/guardian; \
    chown -R www-data:www-data /var/www/portal/attachment_uploads /var/lib/guardian; \
    chown root:admins /opt/scripts/utilities; chmod 0750 /opt/scripts/utilities; \
    chown root:admins /opt/scripts/utilities/utils; chmod 0770 /opt/scripts/utilities/utils; \
    chown root:root /usr/local/bin/safeapache2ctl; chmod 0755 /usr/local/bin/safeapache2ctl; \
    chown root:root /etc/sudoers.d/guardian; chmod 0440 /etc/sudoers.d/guardian; visudo -cf /etc/sudoers.d/guardian; \
    chmod 0755 /usr/local/sbin/guardian-entrypoint /usr/local/sbin/guardian-healthcheck /opt/guardian/seed_gitea.py; \
    a2enmod rewrite headers proxy proxy_http proxy_wstunnel; \
    a2dismod mpm_event 2>/dev/null || true; a2enmod mpm_prefork php8.1; \
    a2dissite 000-default >/dev/null 2>&1 || true; a2ensite guardian; \
    printf '%s\n' 'session.cookie_httponly=0' 'session.cookie_samesite=' 'session.use_strict_mode=0' 'allow_url_include=1' 'upload_max_filesize=12M' 'post_max_size=14M' > /etc/php/8.1/apache2/conf.d/99-guardian.ini; \
    printf '%s\n' 'session.cookie_httponly=0' 'session.cookie_samesite=' 'session.use_strict_mode=0' 'allow_url_include=1' 'upload_max_filesize=12M' 'post_max_size=14M' > /etc/php/8.1/cli/conf.d/99-guardian.ini; \
    ssh-keygen -A; apache2ctl -t; \
    /usr/local/mysql/bin/mysqld --version | grep -F '8.0.43'; \
    /usr/local/bin/gitea --version | grep -F '1.22.1'; \
    find /var/www/portal -type f -name '*.php' -print0 | xargs -0 -n1 php -l; \
    find /opt/guardian /opt/scripts -type f -name '*.py' -print0 | xargs -0 /usr/bin/python3 -m py_compile; \
    bash -n /usr/local/sbin/guardian-entrypoint /usr/local/sbin/guardian-healthcheck
ENV GUARDIAN_DOMAIN=trytopwn.test \
    GUARDIAN_LECTURER_USERNAME=sammy.treat \
    GUARDIAN_LECTURER_PASSWORD=SammyLecturer2026! \
    GUARDIAN_CRIN_PASSWORD=CrinLecturer2026! \
    GUARDIAN_ADMIN_USERNAME=admin \
    GUARDIAN_ADMIN_PASSWORD=Admin2026! \
    GUARDIAN_BOT_INTERVAL=6
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=150s --retries=6 CMD ["/usr/local/sbin/guardian-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","-g","--","/usr/local/sbin/guardian-entrypoint"]
