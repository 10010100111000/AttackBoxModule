FROM ubuntu:24.04 AS template

ARG DINEPRO_COMMIT=4909c8d507cb3d46ae1f63f66aff2d708c9be7a6
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl git python3 \
    && rm -rf /var/lib/apt/lists/*

RUN git init /src \
    && git -C /src remote add origin https://github.com/techmahr/DinePro.git \
    && git -C /src fetch --depth=1 --filter=blob:none origin "$DINEPRO_COMMIT" \
    && git -C /src sparse-checkout init --cone \
    && git -C /src sparse-checkout set assets/css assets/js assets/images \
    && git -C /src checkout --detach FETCH_HEAD

COPY scripts/prepare_template.py /usr/local/bin/prepare_template.py
RUN python3 /usr/local/bin/prepare_template.py /src /out \
    && grep -q 'YUMMY' /out/templates/index.html \
    && grep -q 'action="/book" method="post"' /out/templates/index.html \
    && grep -q 'name="email"' /out/templates/index.html \
    && grep -q 'name="date"' /out/templates/index.html /out/templates/reservation.html /out/templates/menu-classic.html \
    && grep -q 'name="time"' /out/templates/index.html /out/templates/reservation.html /out/templates/menu-classic.html \
    && grep -q 'name="people"' /out/templates/index.html /out/templates/reservation.html /out/templates/menu-classic.html \
    && grep -q 'href="/static/yummy.css"' /out/templates/index.html \
    && grep -q 'action="/contact" method="post"' /out/templates/contact.html \
    && grep -q 'action="/blog/comment" method="post"' /out/templates/blog-details.html \
    && ! grep -R 'fonts.googleapis.com' /out/static/dinepro/css \
    && ! grep -R 'unpkg.com/aos' /out/templates \
    && mkdir -p /out/static/vendor/bootstrap /out/static/vendor/bootstrap-icons/fonts \
    && curl -fsSLo /out/static/vendor/bootstrap/bootstrap.min.css https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css \
    && curl -fsSLo /out/static/vendor/bootstrap/bootstrap.bundle.min.js https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js \
    && curl -fsSLo /out/static/vendor/bootstrap-icons/bootstrap-icons.min.css https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css \
    && curl -fsSLo /out/static/vendor/bootstrap-icons/fonts/bootstrap-icons.woff2 https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/fonts/bootstrap-icons.woff2 \
    && curl -fsSLo /out/static/vendor/bootstrap-icons/fonts/bootstrap-icons.woff https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/fonts/bootstrap-icons.woff


FROM caddy:2.8.4 AS caddy-binary

FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d \
    && chmod 0755 /usr/sbin/policy-rc.d \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
      ca-certificates curl \
      python3 python3-venv python3-pip \
      mysql-server-8.0=8.0.46-0ubuntu0.24.04.6 \
      mysql-client-8.0=8.0.46-0ubuntu0.24.04.6 \
      acl cron openssh-server mercurial rsync zip sudo netcat-openbsd passwd util-linux login \
    && rm -f /usr/sbin/policy-rc.d \
    && rm -rf /var/lib/apt/lists/*

COPY --from=caddy-binary /usr/bin/caddy /usr/bin/caddy


RUN groupadd dev \
    && useradd --gid dev --create-home --shell /bin/bash dev \
    && groupadd qa \
    && useradd --gid qa --create-home --shell /bin/bash qa \
    && printf '%s\n' 'qa:jPAd!XQCtn8Oc@2B' | chpasswd \
    && passwd -l dev \
    && usermod -s /bin/bash mysql \
    && usermod -aG qa www-data \
    && mkdir -p /opt/app /etc/caddy /data/scripts /usr/share/yummy-seed /var/www /run/sshd \
    && chown www-data:www-data /var/www \
    && chmod 0755 /var/www \
    && touch /var/log/yummy-backup.log /var/log/yummy-dbmonitor.log \
    && chown www-data:www-data /var/log/yummy-backup.log \
    && chown mysql:mysql /var/log/yummy-dbmonitor.log \
    && chmod 0640 /var/log/yummy-backup.log \
    && mkdir -p /home/dev/app-production \
    && chown -R dev:dev /home/dev/app-production

COPY --from=template /out/templates/ /opt/app/templates/
COPY --from=template /out/static/dinepro/ /opt/app/static/dinepro/
COPY --from=template /out/static/vendor/ /opt/app/static/vendor/
COPY --from=template /out/DINEPRO-LICENCE.txt /usr/share/doc/yummy/DINEPRO-LICENCE.txt

COPY app.py requirements.txt /opt/app/
COPY config/ /opt/app/config/
COPY middleware/ /opt/app/middleware/
COPY sql/ /opt/app/sql/
COPY templates/ /opt/app/templates/
COPY static/ /opt/app/static/

COPY Caddyfile /etc/caddy/Caddyfile
COPY config/mysql.cnf /etc/mysql/mysql.conf.d/99-yummy.cnf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers-yummy /etc/sudoers.d/yummy

COPY flags/web.txt /opt/app/flags/web.txt
COPY flags/mysql.txt /usr/share/yummy-seed/mysql.txt
COPY flags/user.txt /home/qa/user.txt
COPY flags/root.txt /root/root.txt

COPY scripts/entrypoint.sh /usr/local/bin/yummy-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/yummy-healthcheck
COPY scripts/dbmonitor.sh /data/scripts/dbmonitor.sh
COPY scripts/app_backup.sh /data/scripts/app_backup.sh
COPY scripts/table_cleanup.sh /data/scripts/table_cleanup.sh
COPY scripts/sqlappointments.sql /data/scripts/sqlappointments.sql
COPY scripts/seed-hg-history.sh /usr/local/bin/seed-hg-history

RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --disable-pip-version-check -r /opt/app/requirements.txt \
    && mkdir -p /opt/app/flags \
    && chown -R root:www-data /opt/app \
    && chmod 0775 /opt/app \
    && chmod 0750 /opt/app/flags \
    && chmod 0640 /opt/app/flags/web.txt \
    && chown root:www-data /opt/app/flags/web.txt \
    && chown root:qa /home/qa/user.txt \
    && chmod 0640 /home/qa/user.txt \
    && chmod 0700 /home/qa \
    && chown root:root /root/root.txt \
    && chmod 0600 /root/root.txt \
    && chmod 0400 /usr/share/yummy-seed/mysql.txt \
    && chown root:root /usr/share/yummy-seed/mysql.txt \
    && chmod 0755 /usr/local/bin/yummy-entrypoint /usr/local/bin/yummy-healthcheck /usr/local/bin/seed-hg-history \
    && chmod 0755 /data/scripts/dbmonitor.sh /data/scripts/app_backup.sh /data/scripts/table_cleanup.sh \
    && chmod 0644 /data/scripts/sqlappointments.sql \
    && chown root:root /data/scripts/dbmonitor.sh /data/scripts/app_backup.sh /data/scripts/table_cleanup.sh /data/scripts/sqlappointments.sql \
    && chmod 0777 /data/scripts \
    && chmod 0440 /etc/sudoers.d/yummy \
    && visudo -cf /etc/sudoers.d/yummy \
    && printf '%s\n' '[trusted]' 'users = qa, dev' 'groups = qa, dev' > /home/dev/.hgrc \
    && chown dev:dev /home/dev/.hgrc \
    && /usr/local/bin/seed-hg-history \
    && printf '%s\n' '* * * * * mysql /bin/bash /data/scripts/dbmonitor.sh' '*/15 * * * * mysql /bin/bash /data/scripts/table_cleanup.sh' '* * * * * www-data /bin/bash /data/scripts/app_backup.sh' > /etc/cron.d/yummy \
    && chmod 0644 /etc/cron.d/yummy \
    && chown root:root /etc/cron.d/yummy \
    && caddy version | grep -q 'v2.8.4' \
    && /opt/venv/bin/python -c 'import flask, pymysql, jwt, ics, Crypto, cryptography, sympy' \
    && /opt/venv/bin/python -m py_compile /opt/app/app.py /opt/app/config/signature.py /opt/app/middleware/verification.py \
    && bash -n /usr/local/bin/yummy-entrypoint /usr/local/bin/yummy-healthcheck /usr/local/bin/seed-hg-history /data/scripts/dbmonitor.sh /data/scripts/app_backup.sh /data/scripts/table_cleanup.sh \
    && /usr/bin/caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile \
    && rm -rf /root/.cache /tmp/*

EXPOSE 22 80

HEALTHCHECK --interval=30s --timeout=8s --start-period=90s --retries=3 CMD ["/usr/local/bin/yummy-healthcheck"]

ENTRYPOINT ["/usr/local/bin/yummy-entrypoint"]
