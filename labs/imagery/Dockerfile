FROM python:3.12.7-slim-bookworm AS python-deps
WORKDIR /build
COPY requirements.txt /build/requirements.txt
RUN pip install --no-cache-dir --prefix=/install -r /build/requirements.txt

FROM python:3.12.7-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PORT=8000
RUN apt-get update \
 && apt-get install -y --no-install-recommends bash login chromium imagemagick openssh-server cron sudo curl openssl ca-certificates passwd procps \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1001 web \
 && useradd --uid 1001 --gid web --create-home --home-dir /home/web --shell /bin/bash web \
 && groupadd --gid 1002 mark \
 && useradd --uid 1002 --gid mark --create-home --home-dir /home/mark --shell /bin/bash mark \
 && useradd --system --create-home --home-dir /home/imagerybot --shell /usr/sbin/nologin imagerybot \
 && echo 'mark:$6$ttpImagery2026$KB6Lg4KUURHr5uCkKtHDSy3E4iiACQMp5RauQhrKNLB.3.JKfNX1wCcA4MoMzFJ87EckRHenbbl.4qgQCbArt1' | chpasswd -e \
 && mkdir -p /home/web/web /opt/imagery/bot /opt/imagery/scripts /opt/imagery/seed /home/mark /var/backup /run/sshd /root/.charcol \
 && printf '%s\n' '{"status":1,"mode":"app_password","password_hash":"5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8"}' > /root/.charcol/.charcol_config \
 && printf '[]\n' > /root/.charcol/auto_jobs.json \
 && chmod 0600 /root/.charcol/.charcol_config /root/.charcol/auto_jobs.json \
 && printf '%s\n' 'mark ALL=(ALL) NOPASSWD: /usr/local/bin/charcol' > /etc/sudoers.d/mark-charcol \
 && chmod 0440 /etc/sudoers.d/mark-charcol
COPY --from=python-deps /install /usr/local
WORKDIR /home/web/web
COPY app.py config.py utils.py api_auth.py api_upload.py api_edit.py api_admin.py api_misc.py /home/web/web/
COPY templates/ /home/web/web/templates/
COPY static/ /home/web/web/static/
COPY bot/review.py /opt/imagery/bot/review.py
COPY scripts/entrypoint.sh scripts/set_admin_password.py scripts/build_backup.py /opt/imagery/scripts/
COPY seed/ /opt/imagery/seed/
COPY charcol/charcol.py /usr/local/bin/charcol
COPY sshd_config /etc/ssh/sshd_config
COPY flags/user.txt /home/mark/user.txt
COPY flags/root.txt /root/root.txt
RUN chmod 0755 /opt/imagery/scripts/entrypoint.sh \
 && chmod 0750 /usr/local/bin/charcol \
 && chown root:root /usr/local/bin/charcol \
 && chmod 0640 /home/mark/user.txt \
 && chown mark:mark /home/mark/user.txt \
 && chmod 0600 /root/root.txt \
 && chown root:root /root/root.txt \
 && chown -R web:web /home/web/web \
 && chown -R root:root /opt/imagery \
 && chown imagerybot:imagerybot /opt/imagery/bot/review.py \
 && chmod 0755 /home/web/web /home/web/web/templates /home/web/web/static \
 && python3 /opt/imagery/scripts/build_backup.py \
 && test -x /usr/bin/chromium
EXPOSE 22 8000
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["sh","-c","curl -fsS http://127.0.0.1:8000/healthz >/dev/null && test -f /run/imagery/bot.ready && kill -0 $(pgrep -x sshd | head -n1)"]
ENTRYPOINT ["/opt/imagery/scripts/entrypoint.sh"]
