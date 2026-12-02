FROM ubuntu:22.04 AS needrestart-build
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git make gettext po-debconf perl \
    libmodule-find-perl libmodule-scandeps-perl libproc-processtable-perl \
    libsort-naturally-perl libterm-readkey-perl libintl-perl \
    && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 --branch v3.7 https://github.com/liske/needrestart.git /src/needrestart \
    && make -C /src/needrestart install PREFIX=/usr DESTDIR=/out

FROM ubuntu:22.04 AS runtime
ARG DEBIAN_FRONTEND=noninteractive
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-wsgi-py3 \
    python3 python3-dev python3-flask python3-lxml sqlite3 gcc \
    openssh-server cron sudo supervisor curl ca-certificates \
    perl libmodule-find-perl libmodule-scandeps-perl libproc-processtable-perl \
    libsort-naturally-perl libterm-readkey-perl libintl-perl \
    && rm -rf /var/lib/apt/lists/*

# Jammy's security package is patched. Build upstream needrestart v3.7 so
# the target contains the actual vulnerable interpreter-scan implementation.
COPY --from=needrestart-build /out/ /

RUN useradd --create-home --uid 1000 --shell /bin/bash labuser \
    && echo 'labuser:ConversorLab!2026' | chpasswd \
    && mkdir -p /var/www/conversor.htb/instance /var/www/conversor.htb/scripts \
       /var/www/conversor.htb/static /var/www/conversor.htb/templates /var/www/conversor.htb/uploads \
       /run/sshd /run/apache2 /var/lock/apache2
WORKDIR /var/www/conversor.htb

COPY labs/conversor/app.py /var/www/conversor.htb/app.py
COPY labs/conversor/app.wsgi /var/www/conversor.htb/app.wsgi
COPY labs/conversor/install.md /var/www/conversor.htb/install.md
COPY labs/conversor/templates/ /var/www/conversor.htb/templates/
COPY labs/conversor/static/ /var/www/conversor.htb/static/
COPY labs/conversor/scripts/cleanup_uploads.py /var/www/conversor.htb/scripts/cleanup_uploads.py
COPY labs/conversor/scripts/seed_database.py /tmp/seed_database.py
COPY labs/conversor/scripts/entrypoint.sh /usr/local/bin/conversor-entrypoint
COPY labs/conversor/config/apache-conversor.conf /etc/apache2/sites-available/conversor.conf
COPY labs/conversor/config/sshd_config /etc/ssh/sshd_config
COPY labs/conversor/config/supervisord.conf /etc/supervisor/conf.d/conversor.conf
COPY labs/conversor/config/sudoers-conversor /etc/sudoers.d/conversor
COPY labs/conversor/config/cron-conversor /etc/cron.d/conversor
COPY labs/conversor/flags/web.txt /var/www/conversor.htb/web.txt
COPY labs/conversor/flags/user.txt /home/labuser/user.txt
COPY labs/conversor/flags/root.txt /root/root.txt

RUN set -eux; \
    python3 /tmp/seed_database.py; \
    rm -f /tmp/seed_database.py; \
    chown -R www-data:www-data /var/www/conversor.htb; \
    chmod 0400 /var/www/conversor.htb/web.txt; \
    chown labuser:labuser /home/labuser/user.txt; \
    chmod 0400 /home/labuser/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0400 /root/root.txt; \
    chmod 0755 /usr/local/bin/conversor-entrypoint; \
    chmod 0644 /etc/cron.d/conversor; \
    chmod 0440 /etc/sudoers.d/conversor; \
    visudo -cf /etc/sudoers.d/conversor; \
    a2dissite 000-default; \
    a2enmod wsgi; \
    a2ensite conversor; \
    mkdir -p /tmp/conversor-source/instance /tmp/conversor-source/scripts /tmp/conversor-source/uploads; \
    cp /var/www/conversor.htb/app.py /var/www/conversor.htb/app.wsgi /var/www/conversor.htb/install.md /tmp/conversor-source/; \
    cp -a /var/www/conversor.htb/templates /var/www/conversor.htb/static /tmp/conversor-source/; \
    cp /var/www/conversor.htb/scripts/cleanup_uploads.py /tmp/conversor-source/scripts/; \
    sqlite3 /tmp/conversor-source/instance/users.db 'CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT); CREATE TABLE files (id TEXT PRIMARY KEY, user_id INTEGER, filename TEXT, FOREIGN KEY(user_id) REFERENCES users(id));'; \
    touch /tmp/conversor-source/scripts/.keep /tmp/conversor-source/uploads/.keep; \
    tar -czf /var/www/conversor.htb/source_code.tar.gz -C /tmp/conversor-source .; \
    chown www-data:www-data /var/www/conversor.htb/source_code.tar.gz; \
    rm -rf /tmp/conversor-source; \
    /usr/sbin/needrestart -V | grep -q 'needrestart 3.7'

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=30s --retries=3 \
  CMD ["curl","-fsS","http://127.0.0.1/login"]
ENTRYPOINT ["/usr/local/bin/conversor-entrypoint"]
