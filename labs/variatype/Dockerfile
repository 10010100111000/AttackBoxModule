# syntax=docker/dockerfile:1.7
FROM debian:12-slim AS fontforge-build
ENV DEBIAN_FRONTEND=noninteractive
ARG FONTFORGE_COMMIT=a1dad3e81da03d5d5f3c4c1c1b9b5ca5ebcfcecf
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git cmake ninja-build build-essential pkg-config gettext python3 python3-dev libfreetype6-dev libglib2.0-dev libxml2-dev zlib1g-dev libspiro-dev libuninameslist-dev libreadline-dev libjpeg-dev libpng-dev libtiff-dev libgif-dev && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/fontforge/fontforge.git /src/fontforge && cd /src/fontforge && git checkout "$FONTFORGE_COMMIT" && cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local -DENABLE_GUI=OFF -DENABLE_PYTHON_SCRIPTING=ON -DENABLE_PYTHON_EXTENSION=ON -DENABLE_DOCS=OFF -DENABLE_LIBSPIRO=ON -DENABLE_LIBREADLINE=ON && cmake --build build --parallel 2 && cmake --install build && printf '%s\n' "$FONTFORGE_COMMIT" > /usr/local/FONTFORGE_SOURCE_COMMIT

FROM debian:12-slim AS portal-git
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /portal/public
COPY portal/ ./
COPY scripts/build-portal-git.sh /usr/local/bin/build-portal-git
RUN chmod 0755 /usr/local/bin/build-portal-git && /usr/local/bin/build-portal-git && mv /portal/public/.git /portal/public/portal-git-metadata

FROM debian:12-slim
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates nginx php8.2-fpm python3 python3-venv libpython3.11 openssh-server sudo supervisor cron curl unzip zip tar gzip fontconfig libfreetype6 libglib2.0-0 libxml2 libjpeg62-turbo libpng16-16 libtiff6 libgif7 libspiro1 libuninameslist1 zlib1g libreadline8 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1000 steve \
 && useradd --uid 1000 --create-home --home-dir /home/steve --gid steve --groups www-data --shell /bin/bash steve \
 && useradd --system --create-home --home-dir /opt/variatype --gid www-data --shell /usr/sbin/nologin variatype \
 && mkdir -p /run/sshd /run/php /run/nginx /opt/font-tools/validators /etc/variatype /home/steve/bin /home/steve/processed_fonts /home/steve/quarantine /home/steve/logs /home/steve/.ssh /root/.ssh /var/www/variatype/public /var/www/portal.variatype.test/public/files /tmp/variabype_uploads \
 && chmod 0700 /home/steve/.ssh /root/.ssh \
 && chmod 1777 /tmp/variabype_uploads
COPY --from=fontforge-build /usr/local/ /usr/local/
RUN ldconfig
COPY requirements.txt /opt/variatype/requirements.txt
RUN python3 -m venv /opt/variatype/venv && /opt/variatype/venv/bin/pip install --no-cache-dir -r /opt/variatype/requirements.txt && /opt/variatype/venv/bin/pip install --no-cache-dir --no-deps --target /usr/local/lib/python3.11/dist-packages setuptools==78.1.0
ENV PATH="/opt/variatype/venv/bin:${PATH}"
COPY app.py /opt/variatype/app.py
COPY templates/ /opt/variatype/templates/
COPY static/ /opt/variatype/static/
COPY portal/ /var/www/portal.variatype.test/public/
COPY config/portal-users.php /etc/variatype/portal-users.php
COPY --from=portal-git /portal/public/portal-git-metadata /var/www/portal.variatype.test/public/.git
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/php-fpm-pool.conf /etc/php/8.2/fpm/pool.d/www.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/conf.d/variatype.conf
COPY scripts/entrypoint.sh /usr/local/bin/variatype-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/variatype-healthcheck
COPY scripts/process_client_submissions.sh /home/steve/bin/process_client_submissions.sh
COPY scripts/install_validator.py /opt/font-tools/install_validator.py
COPY flags/user.txt /home/steve/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; \
    chmod 0755 /usr/local/bin/variatype-entrypoint /usr/local/bin/variatype-healthcheck /home/steve/bin/process_client_submissions.sh /opt/font-tools/install_validator.py; \
    chown -R root:root /opt/font-tools; \
    chown root:www-data /etc/variatype /etc/variatype/portal-users.php; chmod 0750 /etc/variatype; chmod 0640 /etc/variatype/portal-users.php; \
    chmod 0755 /opt/font-tools/install_validator.py; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    chown -R variatype:www-data /opt/variatype; \
    chown -R root:www-data /var/www/portal.variatype.test; \
    chmod 2775 /var/www/portal.variatype.test/public /var/www/portal.variatype.test/public/files; \
    chown -R www-data:www-data /var/www/portal.variatype.test/public/files; \
    chown -R steve:steve /home/steve; \
    chown root:steve /home/steve/user.txt; chmod 0640 /home/steve/user.txt; \
    chmod 0700 /home/steve/.ssh /root/.ssh; \
    printf '*/2 * * * * steve /home/steve/bin/process_client_submissions.sh >/dev/null 2>&1\n' > /etc/cron.d/variatype; chmod 0644 /etc/cron.d/variatype; \
    printf 'steve ALL=(root) NOPASSWD: /usr/bin/python3 /opt/font-tools/install_validator.py *\n' > /etc/sudoers.d/variatype; chmod 0440 /etc/sudoers.d/variatype; \
    visudo -cf /etc/sudoers.d/variatype; \
    ssh-keygen -A; \
    php-fpm8.2 -t; \
    /opt/variatype/venv/bin/python -c 'import fontTools; assert fontTools.__version__ == "4.50.0"'; \
    /usr/bin/python3 -c 'import setuptools; assert setuptools.__version__ == "78.1.0"'; \
    /usr/local/bin/fontforge -lang=py -c 'import fontforge'
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=5 CMD ["/usr/local/bin/variatype-healthcheck"]
ENTRYPOINT ["/usr/local/bin/variatype-entrypoint"]
