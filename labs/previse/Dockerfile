FROM ubuntu:18.04

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8

RUN set -eux; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    echo 'mysql-server-5.7 mysql-server/root_password password previse-training-db-2026' | debconf-set-selections; \
    echo 'mysql-server-5.7 mysql-server/root_password_again password previse-training-db-2026' | debconf-set-selections; \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
    apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php7.2 php7.2-cli php7.2-mysql \
      mysql-server-5.7 openssh-server sudo supervisor \
      python2.7 python-minimal curl ca-certificates zip unzip procps iproute2 netcat-openbsd; \
    rm -f /usr/sbin/policy-rc.d; \
    rm -rf /var/lib/apt/lists/*; \
    a2enmod rewrite; \
    ln -sf /usr/bin/python2.7 /usr/bin/python; \
    mkdir -p /run/sshd /run/mysqld /var/log/supervisor /var/backups /opt/scripts /opt/previse /opt/previse/backup-extra /var/www/html

COPY app/ /var/www/html/
COPY scripts/ /opt/previse/scripts/
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/mysql.cnf /etc/mysql/mysql.conf.d/zz-previse.cnf
COPY flags/user.txt /opt/previse/seed/user.txt
COPY flags/root.txt /opt/previse/seed/root.txt
COPY flags/http_response.txt /opt/previse/seed/http_response.txt
COPY flags/backup.txt /opt/previse/seed/backup.txt
COPY flags/www_data.txt /opt/previse/seed/www_data.txt

RUN set -eux; \
    useradd --create-home --home-dir /home/m4lwhere --shell /bin/bash m4lwhere; \
    echo 'm4lwhere:ilovecody112235!' | chpasswd; \
    install -o m4lwhere -g m4lwhere -m 0400 /opt/previse/seed/user.txt /home/m4lwhere/user.txt; \
    install -o root -g root -m 0600 /opt/previse/seed/root.txt /root/root.txt; \
    install -o root -g root -m 0644 /opt/previse/seed/http_response.txt /opt/previse/http_response.flag; \
    install -o root -g root -m 0644 /opt/previse/seed/backup.txt /opt/previse/backup-extra/deployment-notes.txt; \
    install -d -o www-data -g www-data -m 0700 /var/www/.private; \
    install -o www-data -g www-data -m 0400 /opt/previse/seed/www_data.txt /var/www/.private/processing.flag; \
    install -o root -g root -m 0755 /opt/previse/scripts/access_backup.sh /opt/scripts/access_backup.sh; \
    install -o root -g root -m 0644 /opt/previse/scripts/log_process.py /opt/scripts/log_process.py; \
    printf 'Defaults:m4lwhere !env_reset\nDefaults:m4lwhere !secure_path\nm4lwhere ALL=(root) /opt/scripts/access_backup.sh\n' > /etc/sudoers.d/previse-m4lwhere; \
    chmod 0440 /etc/sudoers.d/previse-m4lwhere; \
    visudo -cf /etc/sudoers.d/previse-m4lwhere; \
    chown -R root:root /var/www/html; \
    install -o www-data -g www-data -m 0664 /dev/null /var/www/file_access.log; \
    install -d -o root -g root -m 0755 /var/backups; \
    chmod +x /opt/previse/scripts/entrypoint.sh /opt/previse/scripts/healthcheck.sh; \
    rm -rf /opt/previse/seed

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/opt/previse/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/previse/scripts/entrypoint.sh"]
