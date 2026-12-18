FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      nginx apache2 apache2-suexec-pristine libapache2-mod-fcgid mariadb-server cron \
      php7.4 libapache2-mod-php7.4 php7.4-fpm php7.4-cli php7.4-common \
      php7.4-cgi php7.4-bcmath php7.4-curl php7.4-gd php7.4-imap php7.4-intl \
      php7.4-ldap php7.4-mbstring php7.4-mysql php7.4-opcache \
      php7.4-pspell php7.4-readline php7.4-soap php7.4-sqlite3 \
      php7.4-tidy php7.4-xml php7.4-zip \
      openssh-server curl wget ca-certificates zip unzip \
      python3 python3-pip iproute2 netcat-openbsd procps sudo \
 && rm -rf /var/lib/apt/lists/* \
 && a2enmod rewrite headers suexec fcgid \
 && a2dissite 000-default

RUN groupadd --gid 1000 tobias \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/tobias --shell /bin/bash tobias \
 && echo 'tobias:slowmotionapocalypse' | chpasswd \
 && mkdir -p /var/www/nocturnal/public /var/www/nocturnal/uploads \
      /var/www/nocturnal/backups /var/www/nocturnal/flags \
      /var/www/nocturnal_database /run/sshd

COPY app/ /var/www/nocturnal/public/
COPY flags/web-idor.txt /opt/nocturnal/flags/web-idor.txt
COPY flags/web-rce.txt /var/www/nocturnal/flags/web-rce.txt
COPY flags/user.txt /home/tobias/user.txt
COPY flags/root.txt /root/root.txt
COPY config/000-default.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/ispconfig-autoinstall.ini /tmp/ispconfig-autoinstall.ini
COPY scripts/seed.py /usr/local/bin/nocturnal-seed
COPY scripts/install-ispconfig.sh /usr/local/bin/nocturnal-install-ispconfig
COPY scripts/entrypoint.sh /usr/local/bin/nocturnal-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/nocturnal-healthcheck

# Match the file-manager's published 24 MiB document limit on the public PHP-FPM site.
# Keep the internal ISPConfig CLI runtime configuration unchanged.
RUN printf 'upload_max_filesize=24M\npost_max_size=26M\n' > /etc/php/7.4/fpm/conf.d/99-nocturnal-upload.ini

RUN set -eux; \
    chmod 0755 /usr/local/bin/nocturnal-seed /usr/local/bin/nocturnal-install-ispconfig \
      /usr/local/bin/nocturnal-entrypoint /usr/local/bin/nocturnal-healthcheck; \
    chown -R root:root /var/www/nocturnal/public; \
    find /var/www/nocturnal/public -type d -exec chmod 0755 {} \;; \
    find /var/www/nocturnal/public -type f -exec chmod 0644 {} \;; \
    chown root:www-data /var/www/nocturnal/flags/web-rce.txt; \
    chmod 0640 /var/www/nocturnal/flags/web-rce.txt; \
    chown tobias:tobias /home/tobias/user.txt; \
    chmod 0640 /home/tobias/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    ln -sf /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default; \
    printf 'nocturnal.htb\n' > /etc/hostname; \
    /usr/local/bin/nocturnal-install-ispconfig; \
    sed -i -e '/^Listen 80$/d' -e '/^Listen 443$/d' -e 's/^Listen 8080$/Listen 127.0.0.1:8080/' /etc/apache2/ports.conf; \
    apache2ctl configtest; \
    nginx -t

EXPOSE 22/tcp 80/tcp
HEALTHCHECK --interval=10s --timeout=10s --start-period=30s --retries=4 \
  CMD ["/usr/local/bin/nocturnal-healthcheck"]
ENTRYPOINT ["/usr/local/bin/nocturnal-entrypoint"]
