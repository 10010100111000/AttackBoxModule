# PHP 7.2 is intentional: the original challenge relies on its legacy
# strcmp(array, string) warning/NULL behavior for the authentication bypass.
FROM php:7.2-apache
ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    sed -i \
      -e 's|deb.debian.org/debian|archive.debian.org/debian|g' \
      -e 's|security.debian.org/debian-security|archive.debian.org/debian-security|g' \
      /etc/apt/sources.list; \
    printf '%s\n' 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99archive; \
    apt-get update; \
    apt-get install -y --no-install-recommends openssh-server sudo vim; \
    rm -rf /var/lib/apt/lists/*

# John reuses the password disclosed in the web application's config.php.
RUN set -eux; \
    useradd --create-home --shell /bin/bash john; \
    echo 'john:thisisagoodpassword' | chpasswd; \
    printf '%s\n' 'john ALL=(root) /usr/bin/find' > /etc/sudoers.d/john-find; \
    chmod 0440 /etc/sudoers.d/john-find; \
    mkdir -p /home/john /var/run/sshd /var/www/html/_uploaded /var/lib/base; \
    chmod 0755 /home/john; \
    chown www-data:www-data /var/lib/base; \
    chmod 0700 /var/lib/base; \
    sed -ri 's/^#?PasswordAuthentication .*/PasswordAuthentication yes/' /etc/ssh/sshd_config; \
    sed -ri 's/^#?PermitRootLogin .*/PermitRootLogin no/' /etc/ssh/sshd_config; \
    printf '\nAllowUsers john\n' >> /etc/ssh/sshd_config; \
    visudo -cf /etc/sudoers

# Keep the three privilege milestones separate:
# www-data reads only the Web Flag; john owns user.txt; root owns root.txt.
COPY web_flag.txt /var/lib/base/web.txt
COPY user_flag.txt /home/john/user.txt
COPY root_flag.txt /root/root.txt
RUN chown www-data:www-data /var/lib/base/web.txt && chmod 0400 /var/lib/base/web.txt && \
    chown john:john /home/john/user.txt && chmod 0600 /home/john/user.txt && \
    chown root:root /root/root.txt && chmod 0600 /root/root.txt

COPY apache-base.conf /etc/apache2/conf-available/base-lab.conf
RUN a2enconf base-lab && a2enmod autoindex
COPY public/ /var/www/html/
COPY generate-swap.sh /usr/local/bin/base-generate-swap
RUN set -eux; \
    mkdir -p /var/www/html/_uploaded; \
    chown -R www-data:www-data /var/www/html/_uploaded; \
    chmod 0755 /var/www/html/_uploaded; \
    php -l /var/www/html/contact.php; \
    chmod 0755 /usr/local/bin/base-generate-swap; \
    /usr/local/bin/base-generate-swap

COPY entrypoint.sh /usr/local/bin/base-entrypoint
RUN chmod 0755 /usr/local/bin/base-entrypoint
EXPOSE 80 22
HEALTHCHECK --interval=5s --timeout=3s --retries=3 --start-period=5s \
  CMD php -r "exit(@file_get_contents('http://127.0.0.1/') !== false ? 0 : 1);"
ENTRYPOINT ["/usr/local/bin/base-entrypoint"]
