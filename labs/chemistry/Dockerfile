FROM python:3.9.5-slim-buster AS python-deps
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade "pip<25.1" \
 && pip install --no-cache-dir -r requirements.txt --prefix=/install

FROM python:3.9.5-slim-buster
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN sed -i 's|deb.debian.org/debian|archive.debian.org/debian|g; s|security.debian.org/debian-security|archive.debian.org/debian-security|g' /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y --no-install-recommends openssh-server iptables sqlite3 curl procps net-tools init-system-helpers passwd ca-certificates util-linux tini \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1000 rosa \
 && useradd --uid 1000 --gid rosa --create-home --home-dir /home/rosa --shell /bin/bash rosa \
 && groupadd --gid 1001 app \
 && useradd --uid 1001 --gid app --create-home --home-dir /home/app --shell /bin/bash app \
 && echo 'rosa:unicorniosrosados' | chpasswd \
 && mkdir -p /run/sshd /run/chemistry-secrets /opt/monitoring_site/static /opt/monitoring_site/templates /home/app/instance /home/app/uploads /home/rosa/.ssh /root/.ssh /etc/iptables \
 && chmod 0700 /home/rosa/.ssh /root/.ssh
COPY --from=python-deps /install /usr/local
COPY app.py /home/app/app.py
COPY monitor.py /opt/monitoring_site/app.py
COPY templates/ /home/app/templates/
COPY static/ /home/app/static/
COPY monitor_templates/ /opt/monitoring_site/templates/
COPY monitor_static/ /opt/monitoring_site/static/
COPY monitor_data/ /opt/monitoring_site/data/
COPY samples/example.cif /home/app/static/example.cif
COPY scripts/entrypoint.sh /usr/local/sbin/chemistry-entrypoint
COPY sshd_config /etc/ssh/sshd_config
COPY flags/web.txt /run/chemistry-secrets/web.txt
COPY flags/user.txt /run/chemistry-secrets/user.txt
COPY flags/root.txt /run/chemistry-secrets/root.txt
RUN chmod 0755 /usr/local/sbin/chemistry-entrypoint \
 && chown -R app:app /home/app \
 && chmod 0700 /home/app/instance /home/app/uploads /home/app/static /home/app/templates \
 && chown -R root:root /opt/monitoring_site \
 && chmod 0700 /opt/monitoring_site /opt/monitoring_site/static /opt/monitoring_site/templates /opt/monitoring_site/data \
 && chmod 0700 /run/chemistry-secrets \
 && chmod 0640 /run/chemistry-secrets/web.txt \
 && chown root:app /run/chemistry-secrets/web.txt \
 && chmod 0600 /run/chemistry-secrets/user.txt /run/chemistry-secrets/root.txt
EXPOSE 22 5000
HEALTHCHECK --interval=20s --timeout=5s --start-period=40s --retries=3 CMD ["sh","-c","curl -fsS http://127.0.0.1:5000/ >/dev/null && curl -fsS http://127.0.0.1:8080/ >/dev/null && pgrep -x sshd >/dev/null"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/usr/local/sbin/chemistry-entrypoint"]
