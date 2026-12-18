FROM debian:12-slim AS upstream
ARG BACKDROP_COMMIT=6c95358d78f1eae7edb2956134b45ab43b8afd59
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git \
 && git clone --depth 1 --branch 1.27.1 https://github.com/backdrop/backdrop.git /src \
 && test "$(git -C /src rev-parse HEAD)" = "$BACKDROP_COMMIT"
ARG BEE_COMMIT=9d8e9fe356a8712021ffbff7b5b345c3afedc4ee
RUN git clone --depth 1 --branch 1.x-1.1.0 https://github.com/backdrop-contrib/bee.git /bee \
 && test "$(git -C /bee rev-parse HEAD)" = "$BEE_COMMIT" \
 && rm -rf /bee/.git

# Reproduce a real, recoverable Git history containing a historical settings
# leak. The live settings.php remains the stock installer-managed CMS file.
COPY config/release-auth.txt /tmp/dog-shared-password
RUN set -eu; \
    cp /src/settings.php /tmp/dog-pristine-settings.php; \
    password="$(cat /tmp/dog-shared-password)"; \
    git -C /src switch -c master; \
    git -C /src config user.name 'Dog Blog Maintenance'; \
    git -C /src config user.email 'maintenance@dog.test'; \
    printf '\n$database = "mysql://dog_blog:%s@localhost/dog_blog";\n' "$password" >> /src/settings.php; \
    mkdir -p /src/files/config_dog_blog/active; \
    printf '{"email":"tiffany@dog.test","notification_email":"support@dog.test"}\n' > /src/files/config_dog_blog/active/update.settings.json; \
    git -C /src add -f settings.php files/config_dog_blog/active/update.settings.json; \
    git -C /src commit -m 'todo: customize site aliases' >/dev/null; \
    cp /tmp/dog-pristine-settings.php /src/settings.php; \
    rm -rf /src/files/config_dog_blog /tmp/dog-pristine-settings.php /tmp/dog-shared-password

# Deliberately exempt only the historical Git directory from Backdrop's
# normal hidden-directory deny rule. Keep every other default CMS rule.
RUN sed -i '/^  RewriteCond.*well-known$/a\  RewriteCond %{REQUEST_URI} !^/\\.git/' /src/.htaccess
RUN grep -Fq 'RewriteCond %{REQUEST_URI} !^/\.git/' /src/.htaccess

FROM debian:12-slim AS mailpit
ARG MAILPIT_VERSION=v1.34.1
ARG MAILPIT_SHA256=018fb5d931f8d3725ea46839622fcb89ab2440a104186c7f410a74ada04895cc
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
 && curl -fsSLo /tmp/mailpit.tar.gz "https://github.com/axllent/mailpit/releases/download/${MAILPIT_VERSION}/mailpit-linux-amd64.tar.gz" \
 && echo "${MAILPIT_SHA256}  /tmp/mailpit.tar.gz" | sha256sum -c - \
 && tar -xzf /tmp/mailpit.tar.gz -C /usr/local/bin mailpit \
 && curl -fsSLo /usr/share/doc-mailpit-license https://raw.githubusercontent.com/axllent/mailpit/${MAILPIT_VERSION}/LICENSE \
 && rm -rf /tmp/mailpit.tar.gz /var/lib/apt/lists/*

FROM debian:12-slim
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
 apache2 libapache2-mod-php php-cli php-mysql php-mbstring php-xml php-gd php-curl \
 mariadb-server mariadb-client openssh-server sudo cron curl ca-certificates openssl \
 && rm -rf /var/lib/apt/lists/* /var/www/html/* \
 && a2enmod rewrite \
 && useradd -m -d /home/johncusack -s /bin/bash johncusack \
 && useradd --system --no-create-home --shell /usr/sbin/nologin mailpit \
 && mkdir -p /run/mysqld /run/sshd /var/www/html /opt/dog /etc/sudoers.d /var/lib/mailpit \
 && chown mailpit:mailpit /var/lib/mailpit \
 && chown mysql:mysql /run/mysqld \
 && printf 'johncusack ALL=(root) /usr/local/bin/bee\n' > /etc/sudoers.d/dog-bee \
 && chmod 0440 /etc/sudoers.d/dog-bee \
 && printf 'PasswordAuthentication yes\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/99-dog.conf
COPY --from=mailpit /usr/local/bin/mailpit /usr/local/bin/mailpit
COPY --from=mailpit /usr/share/doc-mailpit-license /usr/share/doc/mailpit/LICENSE
COPY --from=upstream /src/ /var/www/html/
COPY --from=upstream /bee/ /opt/bee/
RUN chmod 0755 /opt/bee/bee.php && ln -s /opt/bee/bee.php /usr/local/bin/bee && bee version
COPY config/release-auth.txt /opt/dog/shared_password
COPY flags/web.txt /opt/dog/web.txt
COPY flags/user.txt /home/johncusack/user.txt
COPY flags/root.txt /root/root.txt
COPY scripts/entrypoint.sh /usr/local/bin/dog-entrypoint
COPY scripts/seed.php /opt/dog/seed.php
COPY config/site.conf /etc/apache2/sites-available/000-default.conf
COPY config/module-cleanup.cron /etc/cron.d/dog-module-cleanup
RUN php_version="$(php -r 'echo PHP_MAJOR_VERSION . "." . PHP_MINOR_VERSION;')" \
 && printf '%s\n' 'sendmail_path = "/usr/local/bin/mailpit sendmail -S 127.0.0.1:1025"' > "/etc/php/${php_version}/apache2/conf.d/99-mailpit.ini" \
 && chmod 0644 /etc/cron.d/dog-module-cleanup \
 && grep -Fqx '*/2 * * * * root rm -rf /var/www/html/modules/*' /etc/cron.d/dog-module-cleanup \
 && chmod 0755 /usr/local/bin/dog-entrypoint \
 && chown root:www-data /opt/dog/web.txt && chmod 0640 /opt/dog/web.txt \
 && chown johncusack:johncusack /home/johncusack/user.txt \
 && chmod 0640 /home/johncusack/user.txt \
 && chmod 0600 /root/root.txt /opt/dog/shared_password \
 && chown www-data:www-data /var/www/html \
 && chmod 0750 /home/johncusack \
 && php -l /opt/dog/seed.php \
 && apache2ctl configtest \
 && visudo -cf /etc/sudoers.d/dog-bee
EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=100s --retries=6 CMD curl -fsS http://127.0.0.1/ | grep -q 'Dog Blog' && curl -fsS http://127.0.0.1:8025/ >/dev/null
ENTRYPOINT ["/usr/local/bin/dog-entrypoint"]
