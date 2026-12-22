# HTB UpDown: Ubuntu Focal, Apache/PHP, OpenSSH, Python 2 and easy_install.
# The original application source is not publicly released; the PHP site is reconstructed
# from externally observable behavior and cross-checked public machine writeups.
FROM ubuntu:20.04
ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php php-cli php-curl php-zip \
      python2.7 python-requests python-setuptools \
      openssh-server sudo curl gcc ca-certificates tar \
 && useradd --create-home --uid 1002 --shell /bin/bash developer \
 && mkdir -p /run/sshd /var/lib/siteisup /opt/updown/flags /opt/updown/host \
      /home/developer/dev /home/developer/.ssh \
 && a2enmod php7.4 setenvif access_compat \
 && sed -i '/<Directory \\/var\\/www\\/>/,/<\\/Directory>/ s/AllowOverride None/AllowOverride All/' /etc/apache2/apache2.conf \
 && printf '%s\\n' \
      'disable_functions = pcntl_alarm,pcntl_fork,pcntl_exec,system,exec,shell_exec,popen,passthru,link,symlink,syslog,dl,mail,stream_socket_sendto,stream_socket_client,fsockopen' \
      > /etc/php/7.4/apache2/conf.d/99-updown.ini \
 && cp /etc/php/7.4/apache2/conf.d/99-updown.ini /etc/php/7.4/cli/conf.d/99-updown.ini \
 && printf '%s\\n' \
      'PasswordAuthentication no' \
      'PubkeyAuthentication yes' \
      'PermitRootLogin no' \
      'AllowUsers developer' \
      >> /etc/ssh/sshd_config \
 && ssh-keygen -A \
 && ssh-keygen -q -m PEM -t rsa -b 2048 -N '' -f /home/developer/.ssh/id_rsa \
 && cat /home/developer/.ssh/id_rsa.pub > /home/developer/.ssh/authorized_keys \
 && EASY_INSTALL="$(command -v easy_install)" \
 && test -n "$EASY_INSTALL" \
 && ln -sf "$EASY_INSTALL" /usr/local/bin/easy_install \
 && printf '%s\\n' 'developer ALL=(ALL) NOPASSWD: /usr/local/bin/easy_install' \
      > /etc/sudoers.d/developer \
 && chmod 0440 /etc/sudoers.d/developer \
 && visudo -cf /etc/sudoers

COPY site/ /var/www/html/
COPY host/siteisup_test.py /home/developer/dev/siteisup_test.py
COPY host/siteisup.c /opt/updown/host/siteisup.c
COPY scripts/entrypoint.sh /usr/local/bin/updown-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/updown-healthcheck
COPY flags/manifest.json /opt/updown/flags/manifest.json
COPY flags/releases/1.0.0.json /opt/updown/flags/1.0.0.json
COPY flags/web.txt /var/lib/siteisup/web.flag
COPY flags/user.txt /home/developer/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    gcc -O2 -Wall -Wextra -o /home/developer/dev/siteisup /opt/updown/host/siteisup.c; \
    mkdir -p /var/www/html/dev/uploads /var/www/html/dev/releases; \
    tar -czf /var/www/html/dev/releases/siteisup-source-2022-09-03.tar.gz \
      -C /var/www/html/dev .htaccess index.php checker.php admin.php changelog.txt stylesheet.css; \
    chown -R www-data:www-data /var/www/html; \
    chmod 0755 /var/www/html /var/www/html/dev /var/www/html/dev/releases; \
    chown www-data:www-data /var/www/html/dev/uploads; \
    chmod 0770 /var/www/html/dev/uploads; \
    chown www-data:www-data /var/lib/siteisup /var/lib/siteisup/web.flag; \
    chmod 0755 /var/lib/siteisup; \
    chmod 0400 /var/lib/siteisup/web.flag; \
    chown root:developer /home/developer/user.txt; \
    chmod 0640 /home/developer/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chown developer:www-data /home/developer/dev /home/developer/dev/siteisup /home/developer/dev/siteisup_test.py; \
    chmod 0750 /home/developer/dev /home/developer/dev/siteisup_test.py; \
    chmod 4750 /home/developer/dev/siteisup; \
    chown -R developer:developer /home/developer/.ssh; \
    chmod 0700 /home/developer/.ssh; \
    chmod 0600 /home/developer/.ssh/id_rsa /home/developer/.ssh/authorized_keys; \
    chmod 0644 /home/developer/.ssh/id_rsa.pub; \
    chown developer:developer /home/developer/user.txt /home/developer/.ssh/id_rsa /home/developer/.ssh/authorized_keys /home/developer/.ssh/id_rsa.pub; \
    chmod 0755 /home/developer; \
    chmod 0755 /usr/local/bin/updown-entrypoint /usr/local/bin/updown-healthcheck; \
    chmod 0644 /var/www/html/index.php /var/www/html/style.css; \
    test "$(stat -c %a /home/developer/dev/siteisup)" = 4750; \
    test "$(stat -c %a /home/developer/user.txt)" = 640; \
    test "$(stat -c %a /root/root.txt)" = 600; \
    test "$(stat -c %a /var/lib/siteisup/web.flag)" = 400; \
    test -x /usr/local/bin/easy_install; \
    visudo -cf /etc/sudoers

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=6s --start-period=35s --retries=3 \
  CMD /usr/local/bin/updown-healthcheck
ENTRYPOINT ["/usr/local/bin/updown-entrypoint"]
