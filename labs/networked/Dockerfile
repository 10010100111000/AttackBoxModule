FROM centos:7.9.2009@sha256:be65f488b7764ad3638f236b7b515b3678369a5124c47b8d32916d6487418ea4

# CentOS 7 is EOL; use its immutable 7.9.2009 vault repositories.
RUN cat > /etc/yum.repos.d/CentOS-Base.repo <<'EOF'
[base]
name=CentOS-7.9.2009 - Base
baseurl=https://vault.centos.org/7.9.2009/os/$basearch/
enabled=1
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-CentOS-7

[updates]
name=CentOS-7.9.2009 - Updates
baseurl=https://vault.centos.org/7.9.2009/updates/$basearch/
enabled=1
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-CentOS-7

[extras]
name=CentOS-7.9.2009 - Extras
baseurl=https://vault.centos.org/7.9.2009/extras/$basearch/
enabled=1
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-CentOS-7
EOF
RUN set -eux; yum -y install \
      httpd php php-cli openssh-server openssh-clients sudo cronie \
      initscripts python curl tar procps-ng iproute \
 && yum clean all \
 && rm -rf /var/cache/yum \
 && test -x /sbin/ifup \
 && rpm -qf /usr/sbin/ifup | grep -q '^initscripts-' \
 && test -f /etc/sysconfig/network-scripts/ifup-eth \
 && php -m | grep -qi '^fileinfo$' \
 && httpd -v 2>&1 | grep -q 'Apache/2.4.6' \
 && php -v | grep -q 'PHP 5.4.16' \
 && ssh -V 2>&1 | grep -q 'OpenSSH_7.4p1'

RUN useradd -m -u 1000 -s /bin/bash guly \
 && passwd -l guly \
 && chmod 0755 /home/guly \
 && mkdir -p /etc/networked

# Keep the CentOS package PHP module configuration, then restore Networked's
# original unanchored handler rule in a separate Apache configuration file.
COPY config/networked.conf /etc/httpd/conf.d/networked.conf
COPY config/php-legacy-handler.conf /etc/httpd/conf.d/zz-networked-php-handler.conf
RUN set -eux; \
    httpd -M 2>&1 | grep -q 'php5_module'; \
    grep -Fq 'AddHandler php5-script .php' /etc/httpd/conf.d/zz-networked-php-handler.conf; \
    grep -Fq 'AddType text/html .php' /etc/httpd/conf.d/zz-networked-php-handler.conf; \
    httpd -t
COPY config/sshd_config /etc/ssh/sshd_config

COPY site/ /var/www/html/
COPY system/check_attack.php /home/guly/check_attack.php
COPY system/changename.sh /usr/local/sbin/changename.sh
COPY flags/web.txt /var/www/private/web.txt
COPY flags/user.txt /home/guly/user.txt
COPY flags/root.txt /root/root.txt
COPY flags/releases/0.1.0.json /etc/networked/release.json

RUN set -eux; \
    mkdir -p /var/www/html/backup /var/www/html/uploads /var/www/private \
             /etc/sysconfig/network-scripts /var/spool/cron /run/httpd /run/sshd; \
    tar -cf /var/www/html/backup/backup.tar -C /var/www/html index.php lib.php photos.php upload.php; \
    chown -R root:root /var/www/html; \
    chmod 0644 /var/www/html/index.php /var/www/html/lib.php \
               /var/www/html/photos.php /var/www/html/upload.php \
               /var/www/html/backup/backup.tar; \
    chown -R apache:apache /var/www/html/uploads; \
    chmod 0775 /var/www/html/uploads; \
    chown apache:apache /var/www/private/web.txt; \
    chmod 0400 /var/www/private/web.txt; \
    chown guly:guly /home/guly/user.txt; \
    chmod 0400 /home/guly/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0400 /root/root.txt; \
    chown root:root /home/guly/check_attack.php; \
    chmod 0444 /home/guly/check_attack.php; \
    chown root:root /usr/local/sbin/changename.sh; \
    chmod 0755 /usr/local/sbin/changename.sh; \
    printf '%s\n' '*/3 * * * * php /home/guly/check_attack.php' > /home/guly/crontab.guly; \
    chown guly:guly /home/guly/crontab.guly; \
    chmod 0644 /home/guly/crontab.guly; \
    printf '%s\n' '*/3 * * * * php /home/guly/check_attack.php' > /var/spool/cron/guly; \
    chown guly:guly /var/spool/cron/guly; \
    chmod 0600 /var/spool/cron/guly; \
    printf '%s\n' 'guly ALL=(root) NOPASSWD: /usr/local/sbin/changename.sh' > /etc/sudoers.d/networked-guly; \
    chmod 0440 /etc/sudoers.d/networked-guly; \
    visudo -cf /etc/sudoers; \
    httpd -t; \
    php -l /var/www/html/lib.php; \
    php -l /var/www/html/photos.php; \
    php -l /var/www/html/upload.php; \
    php -l /home/guly/check_attack.php; \
    bash -n /usr/local/sbin/changename.sh; \
    rpm -q httpd php openssh-server openssh-clients cronie initscripts

COPY scripts/entrypoint.sh /usr/local/bin/networked-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/networked-healthcheck
RUN chmod 0755 /usr/local/bin/networked-entrypoint /usr/local/bin/networked-healthcheck

EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=6 \
  CMD ["/usr/local/bin/networked-healthcheck"]

STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/local/bin/networked-entrypoint"]
