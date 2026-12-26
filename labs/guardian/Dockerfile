# syntax=docker/dockerfile:1.7
# Guardian training lab: code/config layer on the frozen dependency base image.
# Dependencies live in Dockerfile.base, published to GHCR and pinned by digest;
# rebuilding this file never reinstalls apt packages from upstream.
FROM ghcr.io/10010100111000/guardian-base@sha256:2dcf0a537e1f159d9966fe096db7769f0b2e52c171e391bd855ec3626b4fb078 AS runtime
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
ENV GUARDIAN_DOMAIN=ttp \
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
