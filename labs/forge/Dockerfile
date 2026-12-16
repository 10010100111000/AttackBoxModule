# syntax=docker/dockerfile:1.7
FROM debian:bookworm-slim AS python-deps
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir Flask==2.2.5 Werkzeug==2.2.3 requests==2.31.0
FROM debian:bookworm-slim AS runtime
ENV PATH=/opt/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends bash ca-certificates coreutils curl findutils iproute2 apache2 openssh-server python3 sudo util-linux vsftpd ssl-cert && rm -rf /var/lib/apt/lists/* && useradd --system --home /nonexistent --shell /usr/sbin/nologin forge-web && useradd --create-home --home-dir /home/user --shell /bin/bash user && echo 'user:heightofsecurity123!' | chpasswd && mkdir -p /run/sshd /var/run/vsftpd/empty /opt/forge/uploads /home/user/.ssh /home/user/ftp/backup && chown -R user:user /home/user && chmod 0700 /home/user/.ssh && make-ssl-cert generate-default-snakeoil --force-overwrite
COPY --from=python-deps /opt/venv /opt/venv
COPY app.py /opt/forge/app.py
COPY app/ /opt/forge/
COPY config/vsftpd.conf /etc/vsftpd.conf
COPY config/apache-forge.conf /etc/apache2/sites-available/forge.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers-user /etc/sudoers.d/user
COPY scripts/entrypoint.sh /usr/local/bin/forge-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/forge-healthcheck
COPY scripts/remote-manage.py /opt/remote-manage.py
COPY flags/ssrf.txt /opt/forge/flags/ssrf.txt
COPY flags/ftp.txt /home/user/ftp/ftp.txt
COPY flags/user.txt /home/user/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eu; ssh-keygen -q -t ed25519 -N '' -f /home/user/.ssh/id_rsa; cp /home/user/.ssh/id_rsa.pub /home/user/.ssh/authorized_keys; chown -R user:user /home/user; chmod 0700 /home/user/.ssh; chmod 0600 /home/user/.ssh/id_rsa /home/user/.ssh/authorized_keys; cp /home/user/.ssh/id_rsa /home/user/ftp/backup/ssh_key; chown -R user:user /home/user/ftp; chmod 0644 /home/user/ftp/backup/ssh_key /home/user/ftp/ftp.txt; chmod 0400 /home/user/user.txt; chown user:user /home/user/user.txt; chmod 0600 /root/root.txt; chown root:root /root/root.txt; chmod 0755 /opt/forge /opt/forge/app.py /opt/forge/templates /opt/forge/flags; chmod 0644 /opt/forge/flags/ssrf.txt; chown -R forge-web:forge-web /opt/forge/uploads; chmod 0755 /usr/local/bin/forge-entrypoint /usr/local/bin/forge-healthcheck /opt/remote-manage.py; chown root:root /etc/sudoers.d/user /opt/remote-manage.py; chmod 0440 /etc/sudoers.d/user; chmod 0644 /etc/vsftpd.conf /etc/ssh/sshd_config; a2dissite 000-default; a2enmod proxy proxy_http; a2ensite forge; printf 'ServerName localhost\n' >> /etc/apache2/apache2.conf; apache2ctl -t; visudo -cf /etc/sudoers
WORKDIR /opt/forge
EXPOSE 21/tcp 22/tcp 80/tcp
HEALTHCHECK --interval=20s --timeout=5s --start-period=20s --retries=3 CMD ["/usr/local/bin/forge-healthcheck"]
ENTRYPOINT ["/usr/local/bin/forge-entrypoint"]
