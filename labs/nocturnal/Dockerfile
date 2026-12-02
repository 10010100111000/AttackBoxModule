FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update \
 && apt-get install -y --no-install-recommends apache2 mariadb-server cron \
      php7.4 libapache2-mod-php7.4 php7.4-cli php7.4-sqlite3 php7.4-xml php7.4-zip \
      openssh-server curl wget ca-certificates zip unzip python3 iproute2 netcat-openbsd \
 && rm -rf /var/lib/apt/lists/* \
 && a2enmod rewrite headers

RUN groupadd --gid 1000 tobias \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/tobias --shell /bin/bash tobias \
 && echo 'tobias:QuietHarbor-2026!' | chpasswd \
 && mkdir -p /var/www/nocturnal/public /var/www/nocturnal/uploads \
      /var/www/nocturnal/backups /var/www/nocturnal/flags \
      /var/www/nocturnal_database /run/sshd

COPY app/ /var/www/nocturnal/public/
COPY flags/web-idor.txt /opt/nocturnal/flags/web-idor.txt
COPY flags/web-rce.txt /var/www/nocturnal/flags/web-rce.txt
COPY flags/user.txt /home/tobias/user.txt
COPY flags/root.txt /root/root.txt
COPY config/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/ispconfig-autoinstall.ini /tmp/ispconfig-autoinstall.ini
COPY scripts/seed.py /usr/local/bin/nocturnal-seed
COPY scripts/install-ispconfig.sh /usr/local/bin/nocturnal-install-ispconfig
COPY scripts/entrypoint.sh /usr/local/bin/nocturnal-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/nocturnal-healthcheck

RUN chmod 0755 /usr/local/bin/nocturnal-seed /usr/local/bin/nocturnal-install-ispconfig \
      /usr/local/bin/nocturnal-entrypoint /usr/local/bin/nocturnal-healthcheck \
 && chown -R root:root /var/www/nocturnal/public \
 && chown root:www-data /var/www/nocturnal/flags/web-rce.txt \
 && chmod 0640 /var/www/nocturnal/flags/web-rce.txt \
 && chown tobias:tobias /home/tobias/user.txt \
 && chmod 0640 /home/tobias/user.txt \
 && chown root:root /root/root.txt \
 && chmod 0600 /root/root.txt \
 && printf 'nocturnal.htb\n' > /etc/hostname \
 && printf '127.0.0.1 localhost nocturnal.htb\n' >> /etc/hosts \
 && /usr/local/bin/nocturnal-install-ispconfig \
 && sed -i 's/^Listen 8080$/Listen 127.0.0.1:8080/' /etc/apache2/ports.conf \
 && apache2ctl configtest

EXPOSE 22/tcp 80/tcp
HEALTHCHECK --interval=20s --timeout=10s --start-period=120s --retries=6 CMD ["/usr/local/bin/nocturnal-healthcheck"]
ENTRYPOINT ["/usr/local/bin/nocturnal-entrypoint"]
