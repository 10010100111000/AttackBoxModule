# syntax=docker/dockerfile:1
FROM php:7.2.34-apache-buster@sha256:25417b6c9c2e1a52b551ba89087f4d07c216f58784773c9e7a1710a1f6e2b4a1 AS source
ARG PANDORA_CONSOLE_SHA256=aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c
ARG PANDORA_SERVER_SHA256=e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb
RUN set -eu; \
    fetch_sourceforge() { \
      url="$1"; output="$2"; expected="$3"; attempt=1; \
      : > "$output"; \
      while [ "$attempt" -le 5 ]; do \
        if curl --fail --location --connect-timeout 30 --max-time 600 --continue-at - --output "$output" "$url"; then \
          if echo "$expected  $output" | sha256sum -c - >/dev/null 2>&1; then return 0; fi; \
          rm -f "$output"; \
          : > "$output"; \
        elif [ -f "$output" ] && echo "$expected  $output" | sha256sum -c - >/dev/null 2>&1; then \
          return 0; \
        fi; \
        sleep "$attempt"; \
        attempt=$((attempt + 1)); \
      done; \
      echo "Failed to fetch verified SourceForge archive: $output" >&2; \
      return 1; \
    }; \
    sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g' /etc/apt/sources.list \
 && sed -i '/security.debian.org/d' /etc/apt/sources.list \
 && printf 'Acquire::Check-Valid-Until "false";\n' > /etc/apt/apt.conf.d/99archive \
 && apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl tar \
 && mkdir -p /src \
 && fetch_sourceforge \
      "https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/Tarball/pandorafms_console-7.0NG.742.tar.gz/download?use_mirror=netactuate" \
      /tmp/pandorafms_console-7.0NG.742.tar.gz "$PANDORA_CONSOLE_SHA256" \
 && echo "$PANDORA_CONSOLE_SHA256  /tmp/pandorafms_console-7.0NG.742.tar.gz" | sha256sum -c - \
 && fetch_sourceforge \
      "https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742_FIX_PERL2020/Tarball/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz/download?use_mirror=netactuate" \
      /tmp/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz "$PANDORA_SERVER_SHA256" \
 && echo "$PANDORA_SERVER_SHA256  /tmp/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz" | sha256sum -c - \
 && tar -xzf /tmp/pandorafms_console-7.0NG.742.tar.gz -C /src \
 && tar -xzf /tmp/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz -C /src \
 && grep -Fq "\$pandora_version = 'v7.0NG.742';" /src/pandora_console/include/config_process.php \
 && grep -Fq "'PC191218'" /src/pandora_console/include/config_process.php \
 && grep -Fq 'PI_VERSION="7.0NG.742_FIX_PERL2020"' /src/pandora_server/pandora_server_installer \
 && grep -Fq 'PI_BUILD="200103"' /src/pandora_server/pandora_server_installer \
 && ! grep -Fq 'timelocal(' /src/pandora_server/lib/PandoraFMS/Core.pm /src/pandora_server/lib/PandoraFMS/DataServer.pm /src/pandora_server/lib/PandoraFMS/PluginTools.pm /src/pandora_server/lib/PandoraFMS/Tools.pm \
 && grep -Fq 'strftime("%s",' /src/pandora_server/lib/PandoraFMS/Core.pm \
 && grep -Fq 'strftime("%s",' /src/pandora_server/lib/PandoraFMS/DataServer.pm \
 && grep -Fq 'strftime("%s",' /src/pandora_server/lib/PandoraFMS/PluginTools.pm \
 && grep -Fq 'strftime("%s",' /src/pandora_server/lib/PandoraFMS/Tools.pm \
 && ! grep -Fq 'io_safe_input($data[' /src/pandora_console/include/lib/User.php \
 && grep -Fq 'session_id' /src/pandora_console/include/chart_generator.php \
 && grep -Fq 'system(' /src/pandora_console/include/ajax/events.php \
 && grep -Fq 'upload_file_or_zip' /src/pandora_console/include/functions_filemanager.php \
 && printf 'console=7.0NG.742 build=PC191218 sha256=%s\nserver=7.0NG.742_FIX_PERL2020 build=200103 sha256=%s\n' "$PANDORA_CONSOLE_SHA256" "$PANDORA_SERVER_SHA256" > /src/source-versions.txt \
 && rm -f /tmp/pandorafms_console-7.0NG.742.tar.gz /tmp/pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz \
 && rm -rf /var/lib/apt/lists/*

FROM php:7.2.34-apache-buster@sha256:25417b6c9c2e1a52b551ba89087f4d07c216f58784773c9e7a1710a1f6e2b4a1
ARG DEBIAN_FRONTEND=noninteractive
ARG MYSQL_VERSION=5.7.42-1debian10
ENV TZ=Europe/Madrid
COPY --from=source /src/pandora_server /opt/pandora-source/pandora_server
COPY --from=source /src/source-versions.txt /opt/pandora-source/source-versions.txt
COPY src/host_check.c /opt/pandora-build/host_check.c
COPY src/pandora_backup.c /opt/pandora-build/pandora_backup.c
RUN sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g' /etc/apt/sources.list \
 && sed -i '/security.debian.org/d' /etc/apt/sources.list \
 && printf 'Acquire::Check-Valid-Until "false";\n' > /etc/apt/apt.conf.d/99archive \
 && apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl gnupg dirmngr \
 && export GNUPGHOME="$(mktemp -d)" \
 && gpg --batch --keyserver hkps://keyserver.ubuntu.com --recv-keys BCA43417C3B485DD128EC6D4B7B3B788A8D3785C \
 && test "$(gpg --batch --with-colons --fingerprint BCA43417C3B485DD128EC6D4B7B3B788A8D3785C | awk -F: '$1 == "fpr" {print $10; exit}')" = 'BCA43417C3B485DD128EC6D4B7B3B788A8D3785C' \
 && gpg --batch --export BCA43417C3B485DD128EC6D4B7B3B788A8D3785C > /usr/share/keyrings/mysql.gpg \
 && rm -rf "$GNUPGHOME" \
 && echo 'deb [signed-by=/usr/share/keyrings/mysql.gpg] https://repo.mysql.com/apt/debian/ buster mysql-5.7' > /etc/apt/sources.list.d/mysql.list \
 && apt-get update \
 && apt-cache madison mysql-community-server | grep -F "$MYSQL_VERSION" \
 && printf 'mysql-community-server mysql-community-server/root-pass password\n' | debconf-set-selections \
 && printf 'mysql-community-server mysql-community-server/re-root-pass password\n' | debconf-set-selections \
 && printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && chmod 0755 /usr/sbin/policy-rc.d \
 && apt-get install -y --no-install-recommends \
      mysql-community-server="$MYSQL_VERSION" mysql-community-client="$MYSQL_VERSION" \
      libapache2-mpm-itk openssh-server snmpd snmp tini graphviz fping rrdtool \
      gcc make build-essential sudo curl wget unzip procps iproute2 net-tools \
      libpng-dev libjpeg62-turbo-dev libfreetype6-dev libldap2-dev libsnmp-dev \
      libonig-dev libzip-dev libcurl4-openssl-dev libxml2-dev libgettextpo-dev \
      librrds-perl libdbi-perl libdbd-mysql-perl libnetaddr-ip-perl libxml-simple-perl \
      libxml-twig-perl libjson-perl libgeo-ip-perl libsocket6-perl libio-socket-inet6-perl \
      libhtml-parser-perl libtime-hires-perl libwww-perl libnet-snmp-perl libio-socket-ssl-perl libcrypt-ssleay-perl perl openssl \
 && docker-php-ext-configure gd --with-freetype-dir=/usr/include/ --with-jpeg-dir=/usr/include/ \
 && docker-php-ext-install -j2 gd ldap snmp mysqli zip mbstring curl gettext calendar \
 && php -v | grep -F 'PHP 7.2.34' \
 && php -m | grep -E '^(gd|ldap|snmp|mysqli|zip|mbstring|curl|gettext|calendar)$' \
 && gcc -O2 -Wall -Wextra -Werror -o /usr/bin/host_check /opt/pandora-build/host_check.c \
 && gcc -O2 -Wall -Wextra -Werror -o /usr/bin/pandora_backup /opt/pandora-build/pandora_backup.c \
 && groupadd --gid 1002 pandora \
 && useradd --uid 1002 --gid 1002 --create-home --shell /usr/sbin/nologin pandora \
 && chmod 0755 /opt/pandora-source/pandora_server/pandora_server_installer \
 && cd /opt/pandora-source/pandora_server \
 && ./pandora_server_installer --install --force --no-tentacle \
 && cd / \
 && rm -rf /opt/pandora-source/pandora_server \
 && PHP_EXTENSION_DIR="$(php-config --extension-dir)" \
 && runtime_packages="$(for binary in /usr/local/bin/php "$PHP_EXTENSION_DIR"/*.so /usr/lib/apache2/modules/mpm_itk.so /usr/bin/pandora_server /usr/bin/pandora_exec; do [ -f "$binary" ] || continue; ldd "$binary" 2>/dev/null || true; done | awk '/=> \// {print $3} /^\// {print $1}' | sort -u | while IFS= read -r library; do dpkg-query -S "$library" 2>/dev/null | sed -n '1{s/: .*//;p;}'; done | sort -u)" \
 && test -n "$runtime_packages" \
 && apt-mark manual $runtime_packages \
 && apt-get purge -y --auto-remove --purge gcc make build-essential libpng-dev libjpeg62-turbo-dev libfreetype6-dev libldap2-dev libsnmp-dev libonig-dev libzip-dev libcurl4-openssl-dev libxml2-dev libgettextpo-dev \
 && apt-get clean \
 && rm -rf /var/lib/mysql/* /var/cache/apt/archives/* /var/lib/apt/lists/* /usr/share/keyrings/mysql.gpg /opt/pandora-build \
 && groupadd --gid 1000 matt \
 && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash matt \
 && groupadd --gid 1001 daniel \
 && useradd --uid 1001 --gid 1001 --create-home --shell /bin/bash daniel \
 && mkdir -p /var/www/pandora \
 && chown matt:matt /var/www/pandora

COPY --chown=matt:matt --from=source /src/pandora_console /var/www/pandora/pandora_console
COPY --from=source /src/pandora_console/pandoradb.sql /opt/pandora-source/pandoradb.sql
COPY --from=source /src/pandora_console/pandoradb_data.sql /opt/pandora-source/pandoradb_data.sql
COPY database/seed.sql /opt/pandora-source/seed.sql
COPY config/apache-public.conf /etc/apache2/sites-available/000-default.conf
COPY config/apache-pandora.conf /etc/apache2/sites-available/pandora-internal.conf
COPY config/itk.conf /etc/apache2/conf-available/pandora-itk.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/snmpd.conf /etc/snmp/snmpd.conf
COPY config/mysql.cnf /etc/mysql/conf.d/pandora.cnf
COPY config/php-mysql.ini /usr/local/etc/php/conf.d/99-pandora-mysql.ini
COPY public/ /var/www/html/
COPY scripts/entrypoint.sh /usr/local/bin/pandora-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/pandora-healthcheck
COPY --chown=matt:matt flags/user.txt /home/matt/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    rm -f /var/www/pandora/pandora_console/install.php; \
    usermod -a -G www-data matt; \
    mkdir -p /run/sshd /run/mysqld /var/log/pandora /root/.backup /home/matt/.ssh /etc/pandora; \
    chown matt:matt /home/matt/.ssh; chmod 0700 /home/matt/.ssh; \
    chown root:matt /usr/bin/pandora_backup; chmod 4750 /usr/bin/pandora_backup; \
    chown matt:matt /home/matt/user.txt; chmod 0400 /home/matt/user.txt; \
    chown root:root /root/root.txt; chmod 0400 /root/root.txt; \
    chmod 0755 /usr/bin/host_check /usr/local/bin/pandora-entrypoint /usr/local/bin/pandora-healthcheck; \
    chmod 0755 /usr/bin/pandora_backup; chmod 4750 /usr/bin/pandora_backup; \
    a2enmod mpm_prefork mpm_itk rewrite headers; a2enconf pandora-itk; a2ensite pandora-internal; \
    rm -f /etc/apache2/sites-enabled/000-default.conf; a2ensite 000-default; \
    apache2ctl -t; /usr/sbin/sshd -t; \
    rm -f /usr/sbin/policy-rc.d; chown -R mysql:mysql /var/lib/mysql /run/mysqld; \
    rm -rf /var/lib/apt/lists/* /opt/pandora-build

EXPOSE 22/tcp 80/tcp 161/udp
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=3 CMD ["/usr/local/bin/pandora-healthcheck"]
ENTRYPOINT ["/usr/bin/tini", "-g", "--", "/usr/local/bin/pandora-entrypoint"]
CMD ["apache2-foreground"]
