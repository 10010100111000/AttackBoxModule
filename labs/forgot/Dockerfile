# syntax=docker/dockerfile:1.7
FROM ubuntu:20.04 AS varnish-build
ENV DEBIAN_FRONTEND=noninteractive
ARG VARNISH_VERSION=6.2.0
RUN apt-get update && apt-get install -y --no-install-recommends autoconf automake build-essential ca-certificates curl libedit-dev libjemalloc-dev libncurses-dev libpcre3-dev libtool libunwind-dev pkg-config python3-docutils python3-sphinx && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /tmp/build /opt/varnish-stage && curl -fsSL --retry 5 --retry-delay 3 --retry-connrefused --connect-timeout 30 --max-time 300 "https://varnish-cache.org/_downloads/varnish-$VARNISH_VERSION.tgz" -o /tmp/build/varnish.tgz && tar -xzf /tmp/build/varnish.tgz -C /tmp/build && cd "/tmp/build/varnish-$VARNISH_VERSION" && ./configure --prefix=/usr --localstatedir=/var --sysconfdir=/etc --with-unwind --with-jemalloc && make -j2 && make DESTDIR=/opt/varnish-stage install && rm -rf /tmp/build
FROM ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONHASHSEED=42 MYSQL_UNIX_PORT=/run/mysqld/mysqld.sock OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1
ARG MYSQL_VERSION=8.0.31-1ubuntu20.04
RUN set -eux; \
 apt-get update; \
 apt-get install -y --no-install-recommends ca-certificates curl openssh-server openssh-client sudo supervisor tini gcc libc6-dev python3.8 python3.8-dev python3.8-venv python3-pip libedit2 libjemalloc2 libncurses6 libpcre3 libunwind8 libssl1.1 zlib1g libffi7 libstdc++6 libgomp1 procps iproute2 netcat-openbsd libaio1 libmecab2; \
 printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
 mkdir -p /tmp/mysql-bundle; \
 curl -fsSL --retry 5 --retry-delay 3 --retry-connrefused --connect-timeout 30 --max-time 900 https://downloads.mysql.com/archives/get/p/23/file/mysql-server_8.0.31-1ubuntu20.04_amd64.deb-bundle.tar -o /tmp/mysql-bundle.tar; \
 tar -xf /tmp/mysql-bundle.tar -C /tmp/mysql-bundle; \
 dpkg -i /tmp/mysql-bundle/mysql-common_*.deb \
   /tmp/mysql-bundle/mysql-community-client-plugins_*.deb \
   /tmp/mysql-bundle/mysql-community-client-core_*.deb \
   /tmp/mysql-bundle/mysql-community-client_*.deb \
   /tmp/mysql-bundle/mysql-client_*.deb \
   /tmp/mysql-bundle/mysql-community-server-core_*.deb \
   /tmp/mysql-bundle/mysql-community-server_*.deb \
   /tmp/mysql-bundle/mysql-server_*.deb || true; \
 apt-get install -f -y; \
 rm -f /usr/sbin/policy-rc.d; \
 rm -rf /tmp/mysql-bundle /tmp/mysql-bundle.tar /var/lib/apt/lists/*
COPY --from=varnish-build /opt/varnish-stage/usr/ /usr/
RUN echo "/usr/lib/varnish" > /etc/ld.so.conf.d/varnish.conf && ldconfig && groupadd --system vcache && useradd --system --no-create-home --gid vcache --shell /usr/sbin/nologin vcache && useradd --create-home --home-dir /home/diego --shell /bin/bash diego && echo 'diego:dCb#1!x0%gjq' | chpasswd && mkdir -p /run/sshd /run/mysqld /var/lib/forgot/sessions /var/log/supervisor /opt/forgot/app /opt/forgot/scripts /opt/security/lib /etc/varnish /var/varnish /var/lib/varnish /var/log/varnish && chown -R mysql:mysql /var/lib/mysql /run/mysqld && chown -R vcache:vcache /var/varnish /var/lib/varnish /var/log/varnish
COPY requirements.txt /opt/forgot/requirements.txt
RUN python3.8 -m venv /opt/forgot/venv && /opt/forgot/venv/bin/pip install --no-cache-dir --upgrade pip==24.3.1 && /opt/forgot/venv/bin/pip install --no-cache-dir -r /opt/forgot/requirements.txt
COPY app/ /opt/forgot/app/
COPY config/default.vcl /etc/varnish/default.vcl
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/supervisord.conf /etc/supervisor/supervisord.conf
COPY scripts/ /opt/forgot/scripts/
COPY flags/web.txt /opt/forgot/seed/web.txt
COPY flags/user.txt /opt/forgot/seed/user.txt
COPY flags/root.txt /opt/forgot/seed/root.txt
RUN /opt/forgot/venv/bin/python /opt/forgot/scripts/train_models.py && install -d -o root -g root -m 0755 /opt/security/lib && install -o root -g root -m 0755 /opt/forgot/scripts/ml_security.py /opt/security/ml_security.py && install -o diego -g diego -m 0400 /opt/forgot/seed/user.txt /home/diego/user.txt && install -o root -g root -m 0600 /opt/forgot/seed/root.txt /root/root.txt && rm -f /opt/forgot/seed/user.txt /opt/forgot/seed/root.txt && chown -R root:root /opt/forgot/seed && chmod 0700 /opt/forgot/seed && chmod 0400 /opt/forgot/seed/web.txt && printf '%s\n' 'diego ALL=(root) NOPASSWD: /opt/security/ml_security.py' > /etc/sudoers.d/forgot-diego && chmod 0440 /etc/sudoers.d/forgot-diego && visudo -cf /etc/sudoers.d/forgot-diego && chown -R root:root /opt/forgot /opt/security && chmod 0755 /opt/security/ml_security.py && chmod +x /opt/forgot/scripts/*.sh && ssh-keygen -A
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=5 CMD ["/opt/forgot/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/opt/forgot/scripts/entrypoint.sh"]
