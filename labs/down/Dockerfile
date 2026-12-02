# HTB Down original service family: Ubuntu 22.04 / Apache 2.4.52 / curl 7.81.0 / OpenSSH 8.9p1.
# Ubuntu package security revisions change over time; full package versions are recorded by CI.
FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php php-cli curl netcat-traditional openssh-server \
      sudo python3 python3-pip ca-certificates \
 && python3 -m pip install --no-cache-dir cryptocode==0.1 prettytable==3.7.0 \
 && update-alternatives --set nc /bin/nc.traditional \
 && useradd --create-home --uid 1000 --shell /bin/bash aleks \
 && echo 'aleks:1uY3w22uc-Wr{xNHR~+E' | chpasswd \
 && usermod --append --groups sudo aleks \
 && mkdir -p /run/sshd /home/aleks/.local/share/pswm /home/aleks/.ssh /home/aleks/.cache /home/www-data \
 && touch /home/aleks/.sudo_as_admin_successful \
 && rm -rf /var/lib/apt/lists/* /root/.cache/pip
COPY site/index.php /var/www/html/index.php
COPY site/style.css /var/www/html/style.css
COPY vendor/pswm /usr/bin/pswm
COPY vendor/LICENSE /usr/share/doc/pswm/COPYING
COPY vault/pswm /home/aleks/.local/share/pswm/pswm
COPY scripts/entrypoint.sh /usr/local/bin/down-entrypoint
# Four stage-specific release seeds, generated and synchronized before image build.
COPY flags/flag01.txt /var/www/html/user_aeT1xa.txt
COPY flags/flag02.txt /home/www-data/web.txt
COPY flags/user.txt /home/aleks/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    chmod 0755 /usr/bin/pswm /usr/local/bin/down-entrypoint; \
    chown -R aleks:aleks /home/aleks; \
    chmod 0755 /home/aleks /home/aleks/.local /home/aleks/.local/share /home/aleks/.local/share/pswm; \
    chmod 0644 /home/aleks/.local/share/pswm/pswm /home/aleks/.sudo_as_admin_successful; \
    chmod 0700 /home/aleks/.ssh /home/aleks/.cache; \
    chown root:www-data /var/www/html/user_aeT1xa.txt; \
    chmod 0640 /var/www/html/user_aeT1xa.txt; \
    chown www-data:www-data /home/www-data /home/www-data/web.txt; \
    chmod 0700 /home/www-data; \
    chmod 0400 /home/www-data/web.txt; \
    chown aleks:aleks /home/aleks/user.txt; \
    chmod 0400 /home/aleks/user.txt; \
    chmod 0600 /root/root.txt; \
    chmod 0644 /var/www/html/index.php /var/www/html/style.css; \
    test "$(stat -c %a /root/root.txt)" = 600; \
    test "$(stat -c %a /home/aleks/user.txt)" = 400; \
    python3 -c "import cryptocode, pathlib; text=cryptocode.decrypt(pathlib.Path('/home/aleks/.local/share/pswm/pswm').read_text().strip(), 'flower'); assert text and 'aleks@down\taleks\t1uY3w22uc-Wr{xNHR~+E' in text" ; \
    visudo -cf /etc/sudoers
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=6s --start-period=35s --retries=3 \
  CMD /usr/bin/curl -fsS http://127.0.0.1/index.php > /dev/null && /usr/bin/nc -z 127.0.0.1 22
ENTRYPOINT ["/usr/local/bin/down-entrypoint"]
