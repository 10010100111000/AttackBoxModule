FROM ubuntu:22.04 AS build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl python3 python3-pip && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN python3 -m pip install --no-cache-dir --no-compile --target=/install -r /tmp/requirements.txt && rm -f /tmp/requirements.txt
RUN mkdir -p /opt/app \
 && curl -fsSL --retry 3 https://github.com/go-gitea/gitea/releases/download/v1.22.1/gitea-1.22.1-linux-amd64 -o /usr/local/bin/gitea \
 && chmod 0755 /usr/local/bin/gitea \
 && /usr/local/bin/gitea --version | grep -q '1.22.1' \
 && curl -fsSL --retry 3 https://github.com/ImageMagick/ImageMagick/releases/download/7.1.1-35/ImageMagick-d775d2a-gcc-x86_64.AppImage -o /opt/app/ImageMagick-d775d2a-gcc-x86_64.AppImage \
 && chmod 0755 /opt/app/ImageMagick-d775d2a-gcc-x86_64.AppImage

FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/opt/python
RUN apt-get update && apt-get install -y --no-install-recommends apache2 cron curl ca-certificates git sqlite3 openssh-server python3 util-linux tini libfuse2 libfontconfig1 libx11-6 libxext6 libxrender1 libxcb1 libxau6 libxdmcp6 libglib2.0-0 libharfbuzz0b libfribidi0 libjpeg-turbo8 libpng16-16 libtiff5 libwebp7 libheif1 libopenjp2-7 liblcms2-2 liblqr-1-0 libfftw3-double3 libgomp1 libxml2 \
 && rm -rf /var/lib/apt/lists/* \
 && a2enmod proxy proxy_http headers rewrite \
 && groupadd --gid 1000 developer \
 && useradd --uid 1000 --gid developer --create-home --home-dir /home/developer --shell /bin/bash developer \
 && printf 'developer:25282528\n' | chpasswd \
 && mkdir -p /run/sshd /run/apache2 /var/lock/apache2 /opt/app /opt/titanic/flags /opt/scripts /home/developer/gitea/custom/conf /home/developer/gitea/data/gitea /home/developer/gitea/data/git/repositories /usr/local/lib/titanic /usr/local/share/titanic/docker-config \
 && chmod 0755 /home/developer
COPY --from=build /install /opt/python
COPY --from=build /usr/local/bin/gitea /usr/local/bin/gitea
COPY --from=build /opt/app/ImageMagick-d775d2a-gcc-x86_64.AppImage /opt/app/ImageMagick-d775d2a-gcc-x86_64.AppImage
COPY app.py /opt/app/app.py
COPY requirements.txt /opt/app/requirements.txt
COPY templates/ /opt/app/templates/
COPY static/ /opt/app/static/
COPY tickets/ /opt/app/tickets/
COPY config/apache-vhosts.conf /etc/apache2/sites-available/titanic.conf
COPY config/gitea-app.ini /home/developer/gitea/custom/conf/app.ini
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/magick-wrapper.sh /usr/bin/magick
COPY scripts/identify_images.sh /opt/scripts/identify_images.sh
COPY scripts/titanic-images.cron /etc/cron.d/titanic-images
COPY scripts/entrypoint.sh /usr/local/sbin/titanic-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/titanic-healthcheck
COPY scripts/seed_gitea.py /usr/local/lib/titanic/seed_gitea.py
COPY seed_data/docker-config/ /usr/local/share/titanic/docker-config/
COPY flags/ /opt/titanic/flags/
COPY private/ /var/backups/titanic/
COPY LICENSE-GITEA.txt /usr/share/doc/titanic/LICENSE-GITEA.txt
COPY LICENSE-IMAGEMAGICK.txt /usr/share/doc/titanic/LICENSE-IMAGEMAGICK.txt
RUN set -eux; chmod 0644 /etc/cron.d/titanic-images; chmod 0755 /usr/bin/magick /opt/scripts/identify_images.sh /usr/local/sbin/titanic-entrypoint /usr/local/sbin/titanic-healthcheck /usr/local/lib/titanic/seed_gitea.py; chown -R developer:developer /home/developer; install -d -o www-data -g www-data -m 0750 /opt/app/tickets; install -d -o root -g developer -m 0770 /opt/app/static/assets/images; chown -R www-data:www-data /opt/app/tickets; install -d -o root -g root -m 0755 /opt/scripts /opt/titanic/flags; chmod 0700 /opt/titanic/flags; chmod 0400 /opt/titanic/flags/*.txt /opt/titanic/flags/releases/*.json; install -d -o root -g www-data -m 0750 /var/backups/titanic; chown root:www-data /var/backups/titanic/booking-archive.json; chmod 0440 /var/backups/titanic/booking-archive.json; a2dissite 000-default >/dev/null 2>&1 || true; a2ensite titanic >/dev/null; /usr/bin/magick --version | grep -q '7.1.1-35'; cd /opt/app/static/assets/images; /usr/bin/magick -size 1x1 xc:white liner.jpg; test -s liner.jpg; chown root:developer liner.jpg; chmod 0640 liner.jpg; install -o root -g developer -m 0640 /dev/null metadata.log; /usr/local/bin/gitea --version | grep -q '1.22.1'; rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub; apachectl -t
EXPOSE 22 80
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=4 CMD ["/usr/local/sbin/titanic-healthcheck"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/usr/local/sbin/titanic-entrypoint"]
