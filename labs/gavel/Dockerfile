FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN apt-get update && apt-get install -y --no-install-recommends apache2 apache2-utils libapache2-mod-php8.1 util-linux git curl ca-certificates php8.1 php8.1-cli php8.1-common php8.1-mysql php8.1-xml php8.1-mbstring php8.1-curl php8.1-dev php8.1-opcache php-pear build-essential pkg-config libyaml-dev libjson-c-dev mysql-server openssh-server && pecl install runkit7-4.0.0a6 && echo "extension=runkit7.so" > /etc/php/8.1/mods-available/runkit7.ini && phpenmod runkit7 && (phpdismod -s ALL opcache || true) && rm -rf /var/lib/apt/lists/*
RUN a2enmod rewrite headers php8.1 && mkdir -p /run/sshd /var/run/mysqld /opt/gavel/.config/php /opt/gavel/submission /opt/gavel/flags /root/.gavel-seed && chmod 0700 /root/.gavel-seed
COPY app/ /var/www/html/gavel/
COPY database/init.sql /opt/gavel/init.sql
COPY daemon/ /opt/gavel/src/
COPY config/php-sandbox.ini /opt/gavel/.config/php/php.ini
COPY config/apache-gavel.conf /etc/apache2/sites-available/000-default.conf
COPY scripts/entrypoint.sh /usr/local/bin/gavel-entrypoint
COPY flags/flag01.txt /root/.gavel-seed/flag01.txt
COPY flags/web.txt /root/.gavel-seed/web.txt
COPY flags/user.txt /root/.gavel-seed/user.txt
COPY flags/root.txt /root/.gavel-seed/root.txt
RUN set -eux; groupadd --system gavel-seller; useradd --create-home --shell /bin/bash auctioneer; usermod -a -G gavel-seller auctioneer; echo 'auctioneer:midnight1' | chpasswd; printf '\nDenyUsers auctioneer\n' >> /etc/ssh/sshd_config; sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config; cd /opt/gavel/src; gcc -O2 -Wall -Wextra -D_FORTIFY_SOURCE=2 -fstack-protector-strong -o /opt/gavel/gaveld gaveld.c -ljson-c -lyaml; gcc -O2 -Wall -Wextra -D_FORTIFY_SOURCE=2 -fstack-protector-strong -o /usr/local/bin/gavel-util gavel-util.c -ljson-c -lyaml; chown root:gavel-seller /usr/local/bin/gavel-util; chmod 0755 /usr/local/bin/gavel-util; chown root:root /opt/gavel/gaveld; chmod 0750 /opt/gavel/gaveld; chown -R root:root /opt/gavel; chmod 0755 /opt/gavel; chmod 0755 /usr/local/bin/gavel-entrypoint; chmod 0644 /opt/gavel/.config/php/php.ini; chown -R root:root /root/.gavel-seed; chmod 0700 /root/.gavel-seed; chmod 0400 /root/.gavel-seed/*; install -o auctioneer -g auctioneer -m 0600 /dev/null /home/auctioneer/user.txt; install -o root -g root -m 0400 /dev/null /root/root.txt; cd /var/www/html/gavel; git init; git config user.email 'gavel@trytopwn.invalid'; git config user.name 'Gavel Source Snapshot'; git add .; git commit -m 'gavel auction ready'; chown -R root:www-data /var/www/html/gavel; chmod -R 0750 /var/www/html/gavel; find /var/www/html/gavel -type f -exec chmod 0640 {} \;; chmod 0750 /var/www/html/gavel/.git
EXPOSE 22 80
HEALTHCHECK --interval=5s --timeout=3s --start-period=35s --retries=12 CMD bash -ec 'curl -fsS -H "Host: gavel.htb" http://127.0.0.1/health.php >/tmp/gavel-health 2>/tmp/gavel-curl.err || { echo "HTTP health request failed"; cat /tmp/gavel-curl.err; tail -n 40 /var/log/apache2/gavel-error.log 2>/dev/null || true; exit 1; }; grep -qx ok /tmp/gavel-health || { echo "Unexpected HTTP health body:"; cat /tmp/gavel-health; tail -n 40 /var/log/apache2/gavel-error.log 2>/dev/null || true; exit 1; }; mysqladmin --protocol=socket -uroot ping --silent || { echo "MySQL socket ping failed"; tail -n 40 /var/log/mysql/error.log 2>/dev/null || true; exit 1; }'
ENTRYPOINT ["/usr/local/bin/gavel-entrypoint"]
