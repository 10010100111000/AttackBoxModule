# syntax=docker/dockerfile:1.7
FROM python:3.6.15-slim-buster AS build
ARG DEBIAN_FRONTEND=noninteractive
RUN sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g; s|security.debian.org/debian-security|archive.debian.org/debian-security|g' /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y --no-install-recommends \
      build-essential gcc pkg-config \
      libdbus-1-dev libglib2.0-dev libsystemd-dev \
      default-libmysqlclient-dev libmariadb-dev-compat \
      libffi-dev libssl-dev \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /build
COPY requirements-consumer.txt requirements-authorization.txt ./
RUN python -m pip install --no-cache-dir --upgrade pip==21.3.1 setuptools==59.6.0 wheel==0.37.1 \
 && python -m pip install --no-cache-dir --prefix=/install \
      -r requirements-consumer.txt -r requirements-authorization.txt
COPY services/dbus-server.c ./dbus-server.c
RUN mkdir -p /out \
 && gcc -O2 -Wall -Wextra -Werror dbus-server.c -o /out/oouch-dbus-server $(pkg-config --cflags --libs libsystemd)

FROM python:3.6.15-slim-buster AS runtime
ARG DEBIAN_FRONTEND=noninteractive
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/install/lib/python3.6/site-packages:/opt/oouch/consumer \
    PATH=/install/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
RUN sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g; s|security.debian.org/debian-security|archive.debian.org/debian-security|g' /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y --no-install-recommends \
      mariadb-server nginx openssh-server vsftpd dbus supervisor iptables \
      libdbus-1-3 libglib2.0-0 libsystemd0 libmariadb3 \
      ca-certificates curl procps iproute2 netcat-openbsd \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
COPY --from=build /install /install
COPY --from=build /out/oouch-dbus-server /usr/local/sbin/oouch-dbus-server

RUN useradd --create-home --uid 1000 --shell /bin/bash qtc \
 && useradd --create-home --uid 1001 --shell /bin/bash qtc-app \
 && passwd -d qtc >/dev/null && passwd -d qtc-app >/dev/null \
 && install -d -o root -g root -m 0755 /opt/oouch /opt/oouch/documents /code/oouch \
 && install -d -o root -g root -m 0755 /etc/oouch /srv/ftp \
 && install -d -o root -g root -m 0555 /var/run/vsftpd/empty \
 && install -d -o root -g root -m 0755 /var/lib/oouch /run/sshd /run/mysqld /run/dbus \
 && install -d -o qtc -g qtc -m 0700 /home/qtc/.ssh \
 && install -d -o qtc-app -g qtc-app -m 0700 /home/qtc-app/.ssh \
 && install -d -o www-data -g www-data -m 0755 /opt/oouch/authorization/static-root

COPY consumer/ /opt/oouch/consumer/
COPY authorization/ /opt/oouch/authorization/
COPY documents/ /opt/oouch/documents/
COPY config/ /etc/oouch/
COPY config/htb.oouch.Block.conf /etc/dbus-1/system.d/htb.oouch.Block.conf
COPY scripts/entrypoint.sh /usr/local/bin/oouch-entrypoint
COPY scripts/start-dbus.sh /usr/local/bin/oouch-start-dbus
COPY scripts/start-dbus-server.sh /usr/local/bin/oouch-start-dbus-server
COPY scripts/start-consumer-uwsgi.sh /usr/local/bin/oouch-start-consumer-uwsgi
COPY scripts/healthcheck.sh /usr/local/bin/oouch-healthcheck
COPY flags/web.txt /opt/oouch/documents/security_review.txt
COPY flags/user.txt /home/qtc/user.txt
COPY flags/root.txt /root/root.txt

RUN set -eux; \
    chmod 0700 /usr/local/bin/oouch-entrypoint /usr/local/bin/oouch-start-dbus /usr/local/bin/oouch-start-dbus-server /usr/local/bin/oouch-start-consumer-uwsgi /usr/local/bin/oouch-healthcheck /usr/local/sbin/oouch-dbus-server; \
    chown -R root:root /opt/oouch /code; \
    chown -R root:www-data /opt/oouch/consumer /opt/oouch/authorization /opt/oouch/documents /etc/oouch; \
    find /opt/oouch/consumer /opt/oouch/authorization /opt/oouch/documents /etc/oouch -type d -exec chmod 0755 {} \; \
    find /opt/oouch/consumer /opt/oouch/authorization /opt/oouch/documents /etc/oouch -type f -exec chmod 0640 {} \; \
    chmod 0644 /opt/oouch/consumer/app.py; \
    chmod 2750 /opt/oouch/authorization/static-root; \
    chmod 0755 /opt/oouch /opt/oouch/consumer /opt/oouch/authorization /opt/oouch/documents /code /code/oouch; \
    chown root:www-data /opt/oouch/documents/security_review.txt; chmod 0640 /opt/oouch/documents/security_review.txt; \
    chown qtc:qtc /home/qtc/user.txt; chmod 0400 /home/qtc/user.txt; \
    chown root:root /root/root.txt; chmod 0400 /root/root.txt; \
    ln -s /opt/oouch/consumer/app.py /code/oouch/routes.py; \
    rm -f /etc/nginx/sites-enabled/default; \
    ln -sf /etc/oouch/nginx.conf /etc/nginx/sites-available/oouch; \
    ln -sf /etc/nginx/sites-available/oouch /etc/nginx/sites-enabled/oouch; \
    nginx -t

EXPOSE 21 22 5000 8000 21100
HEALTHCHECK --interval=15s --timeout=6s --start-period=45s --retries=5 CMD ["/usr/local/bin/oouch-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/local/bin/oouch-entrypoint"]
