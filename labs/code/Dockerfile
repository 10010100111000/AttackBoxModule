FROM golang:1.23-bookworm AS backy-build
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && git clone https://github.com/vdbsh/backy.git /src && cd /src && git checkout 7f3a1112d9aed2fdf4ff76bc1442e2751dd9623e && CGO_ENABLED=0 go build -trimpath -o /backy backy.go
FROM node:22-alpine AS editor-assets
RUN mkdir -p /cm && cd /cm && package="$(npm pack codemirror@5.65.16 --silent)" && tar -xzf "$package" --strip-components=1 && rm "$package"
FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends openssh-server sudo jq tar bzip2 rsync curl ca-certificates && rm -rf /var/lib/apt/lists/* && useradd -m -d /home/app-production -s /bin/bash app-production && useradd -m -d /home/martin -s /bin/bash martin && mkdir -p /run/sshd /home/app-production/app/instance /home/martin/backups && printf 'martin ALL=(root) NOPASSWD: /usr/bin/backy.sh\n' > /etc/sudoers.d/code-backy && chmod 0440 /etc/sudoers.d/code-backy && printf 'PasswordAuthentication yes\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/99-code.conf
COPY --from=backy-build /backy /usr/bin/backy
WORKDIR /home/app-production/app
COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./
COPY --from=editor-assets /cm/lib/codemirror.js ./static/vendor/codemirror.js
COPY --from=editor-assets /cm/lib/codemirror.css ./static/vendor/codemirror.css
COPY --from=editor-assets /cm/mode/python/python.js ./static/vendor/python.js
COPY --from=editor-assets /cm/theme/dracula.css ./static/vendor/dracula.css
COPY scripts/backy.sh /usr/bin/backy.sh
COPY scripts/entrypoint.sh /usr/local/sbin/code-entrypoint
COPY scripts/example-task.json /home/martin/backups/task.json
COPY flags/user.txt /home/app-production/user.txt
COPY flags/root.txt /root/root.txt
RUN chmod 0755 /usr/bin/backy /usr/bin/backy.sh /usr/local/sbin/code-entrypoint && chown -R app-production:app-production /home/app-production/app && chown -R martin:martin /home/martin && chown root:app-production /home/app-production/user.txt && chmod 0640 /home/app-production/user.txt && chmod 0750 /home/app-production && chmod 0600 /root/root.txt && visudo -cf /etc/sudoers.d/code-backy && runuser -u app-production -- python -c 'import app' && tar -cjf /home/martin/backups/code_home_app-production_app_2024_August.tar.bz2 -C /home/app-production app && chown martin:martin /home/martin/backups/code_home_app-production_app_2024_August.tar.bz2 && chmod 0644 /home/martin/backups/code_home_app-production_app_2024_August.tar.bz2 && python -m compileall -q /home/app-production/app
EXPOSE 22 5000
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=4 CMD curl -fsS http://127.0.0.1:5000/ | grep -q 'Python Code Editor'
ENTRYPOINT ["/usr/local/sbin/code-entrypoint"]
