FROM ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214
ENV DEBIAN_FRONTEND=noninteractive PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl libssl1.1 nginx openssh-server python3 python3-pip util-linux && rm -rf /var/lib/apt/lists/*
# Vulnerable OMI 1.6.8-0 and matching SCXCore provider 1.6.6-0.
RUN set -eux; \
  curl -fL --retry 4 --retry-delay 2 -o /tmp/omi.deb https://github.com/microsoft/omi/releases/download/v1.6.8-0/omi-1.6.8-0.ssl_110.ulinux.x64.deb; \
  test "$(stat -c %s /tmp/omi.deb)" -eq 1859870; \
  echo "1a5d241db018278357783875eb655520  /tmp/omi.deb" | md5sum -c -; \
  printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d; \
  dpkg -i /tmp/omi.deb; \
  curl -fL --retry 4 --retry-delay 2 -o /tmp/scx.deb https://github.com/microsoft/SCXcore/releases/download/1.6.6-0/scx-1.6.6-0.ssl_110.universal.x64.deb; \
  test "$(stat -c %s /tmp/scx.deb)" -eq 2063150; \
  echo "9fdb82585f8d1b2074071e1da57e024e  /tmp/scx.deb" | md5sum -c -; \
  dpkg -i /tmp/scx.deb; \
  rm -f /usr/sbin/policy-rc.d /tmp/omi.deb /tmp/scx.deb; \
  dpkg-query -W omi | grep -Fq '1.6.8-0'; \
  dpkg-query -W scx | grep -Fq '1.6.6-0'; \
  conf=/etc/opt/omi/conf/omiserver.conf; \
  if grep -qE '^[[:space:]]*httpport=' "$conf"; then sed -i -E 's/^[[:space:]]*httpport=.*/httpport=5985/' "$conf"; else echo 'httpport=5985' >> "$conf"; fi; \
  if grep -qE '^[[:space:]]*httpsport=' "$conf"; then sed -i -E 's/^[[:space:]]*httpsport=.*/httpsport=5986/' "$conf"; else echo 'httpsport=5986' >> "$conf"; fi; \
  grep -q '^httpport=5985$' "$conf"; grep -q '^httpsport=5986$' "$conf"
WORKDIR /opt/app
COPY requirements.txt /opt/app/requirements.txt
RUN pip3 install --no-cache-dir -r /opt/app/requirements.txt
RUN groupadd --gid 1000 htb && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/htb --shell /bin/bash htb && passwd -l htb && mkdir -p /opt/app/app/lib /opt/app/data /var/www/html /run/sshd
COPY app/ /opt/app/app/
COPY data/jarms.json /opt/app/data/jarms.json
COPY site/ /var/www/html/
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/bin/jarmis-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/jarmis-healthcheck
COPY flags/user.txt /home/htb/user.txt
COPY flags/root.txt /root/root.txt
RUN set -eux; chown -R htb:htb /opt/app; chmod 0444 /opt/app/data/jarms.json; chown htb:htb /home/htb/user.txt; chmod 0400 /home/htb/user.txt; chown root:root /root/root.txt; chmod 0400 /root/root.txt; chmod 0644 /var/www/html/*; chmod 0755 /usr/local/bin/jarmis-entrypoint /usr/local/bin/jarmis-healthcheck; ssh-keygen -A; /usr/sbin/sshd -t -f /etc/ssh/sshd_config
EXPOSE 22/tcp 80/tcp
HEALTHCHECK --interval=10s --timeout=8s --start-period=35s --retries=6 CMD ["/usr/local/bin/jarmis-healthcheck"]
ENTRYPOINT ["/usr/local/bin/jarmis-entrypoint"]
