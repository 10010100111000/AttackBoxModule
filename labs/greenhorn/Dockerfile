# syntax=docker/dockerfile:1.7
FROM ubuntu:20.04

ARG TARGETARCH=amd64
ARG GITEA_VERSION=1.21.11
ARG PLUCK_REF=4.7.18
ARG PLUCK_COMMIT=8611e20344ddc74c12855fd0a61b8000b56496be

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git openssl xz-utils \
      nginx supervisor \
      php7.4-fpm php7.4-cli php7.4-curl php7.4-gd php7.4-mbstring php7.4-xml php7.4-zip \
    && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    test "$TARGETARCH" = "amd64"; \
    curl -fsSL --retry 5 --retry-delay 2 \
      "https://github.com/go-gitea/gitea/releases/download/v${GITEA_VERSION}/gitea-${GITEA_VERSION}-linux-amd64.xz" \
      -o "/tmp/gitea-${GITEA_VERSION}-linux-amd64.xz"; \
    curl -fsSL --retry 5 --retry-delay 2 \
      "https://github.com/go-gitea/gitea/releases/download/v${GITEA_VERSION}/gitea-${GITEA_VERSION}-linux-amd64.xz.sha256" \
      -o "/tmp/gitea-${GITEA_VERSION}-linux-amd64.xz.sha256"; \
    cd /tmp; \
    sha256sum -c "gitea-${GITEA_VERSION}-linux-amd64.xz.sha256"; \
    xz -d "gitea-${GITEA_VERSION}-linux-amd64.xz"; \
    install -o root -g root -m 0755 "gitea-${GITEA_VERSION}-linux-amd64" /usr/local/bin/gitea; \
    rm -f /tmp/gitea-*

COPY config/ /opt/greenhorn/config/
COPY scripts/ /opt/greenhorn/scripts/
COPY flags/web.txt /opt/greenhorn/flags/web.txt

RUN set -eux; \
    groupadd --system git; \
    useradd --system --gid git --home-dir /var/lib/gitea --shell /usr/sbin/nologin git; \
    mkdir -p /etc/gitea /var/lib/gitea/data /var/lib/gitea/custom/conf \
      /var/lib/gitea/log /var/www/html /run/php /run/supervisor \
      /var/log/supervisor /opt/greenhorn/flags; \
    chmod 0755 /opt/greenhorn/scripts/*.sh; \
    rm -f /etc/nginx/sites-enabled/default; \
    ln -s /opt/greenhorn/config/nginx.conf /etc/nginx/sites-enabled/greenhorn; \
    cp /opt/greenhorn/config/php.ini /etc/php/7.4/fpm/conf.d/99-greenhorn.ini; \
    cp /opt/greenhorn/config/supervisord.conf /etc/supervisor/conf.d/greenhorn.conf; \
    chown -R git:git /var/lib/gitea; \
    GITEA_SECRET_KEY="$(openssl rand -base64 32 | tr -d '\n')"; \
    GITEA_INTERNAL_TOKEN="$(openssl rand -base64 32 | tr -d '\n')"; \
    GITEA_OAUTH2_JWT_SECRET="$(openssl rand -base64 32 | tr '+/' '-_' | tr -d '=\n')"; \
    sed -e "s|__SECRET_KEY__|${GITEA_SECRET_KEY}|g" \
        -e "s|__INTERNAL_TOKEN__|${GITEA_INTERNAL_TOKEN}|g" \
        -e "s|__OAUTH2_JWT_SECRET__|${GITEA_OAUTH2_JWT_SECRET}|g" \
        /opt/greenhorn/config/gitea/app.ini > /etc/gitea/app.ini; \
    chown root:git /etc/gitea/app.ini; \
    chmod 0640 /etc/gitea/app.ini; \
    unset GITEA_SECRET_KEY GITEA_INTERNAL_TOKEN GITEA_OAUTH2_JWT_SECRET

RUN set -eux; \
    GITEA_ADMIN_PASSWORD="$(openssl rand -hex 24)"; \
    runuser -u git -- env GITEA_WORK_DIR=/var/lib/gitea GITEA_CUSTOM=/var/lib/gitea/custom \
      /usr/local/bin/gitea --config /etc/gitea/app.ini migrate; \
    runuser -u git -- env GITEA_WORK_DIR=/var/lib/gitea GITEA_CUSTOM=/var/lib/gitea/custom \
      /usr/local/bin/gitea --config /etc/gitea/app.ini admin user create \
      --username GreenAdmin --password "$GITEA_ADMIN_PASSWORD" \
      --email admin@greenhorn.ttp --admin; \
    runuser -u git -- env GITEA_WORK_DIR=/var/lib/gitea GITEA_CUSTOM=/var/lib/gitea/custom \
      /usr/local/bin/gitea --config /etc/gitea/app.ini web \
      >/tmp/gitea-seed.log 2>&1 & GITEA_PID=$!; \
    trap 'kill "$GITEA_PID" 2>/dev/null || true; wait "$GITEA_PID" 2>/dev/null || true' EXIT; \
    READY=0; \
    for attempt in $(seq 1 60); do \
      if curl --max-time 5 --resolve greenhorn.ttp:3000:127.0.0.1 -fsS http://greenhorn.ttp:3000/ >/dev/null; then READY=1; break; fi; \
      sleep 1; \
    done; \
    if [ "$READY" != "1" ]; then cat /tmp/gitea-seed.log; exit 1; fi; \
    curl --max-time 20 --resolve greenhorn.ttp:3000:127.0.0.1 -fsS -u "GreenAdmin:${GITEA_ADMIN_PASSWORD}" \
      -H "Content-Type: application/json" \
      -d '{"name":"GreenHorn","description":"GreenHorn CMS source","private":false,"auto_init":false}' \
      http://greenhorn.ttp:3000/api/v1/user/repos >/dev/null; \
    git clone --depth 1 --branch "$PLUCK_REF" https://github.com/pluck-cms/pluck.git /var/www/html/pluck; \
    test "$(git -C /var/www/html/pluck rev-parse HEAD)" = "$PLUCK_COMMIT"; \
    mv /var/www/html/pluck/.git /tmp/pluck-upstream-git; \
    git -C /var/www/html/pluck init; \
    git -C /var/www/html/pluck checkout -b main; \
    git -C /var/www/html/pluck config user.name "GreenAdmin"; \
    git -C /var/www/html/pluck config user.email "admin@greenhorn.ttp"; \
    printf '%s\n' \
      '<?php' \
      '$ww = '\''d5443aef1b64544f3685bf112f6c405218c573c7279a831b1fe9612e3a4d770486743c5580556c0d838b51749de15530f87fb793afdcc689b6b39024d7790163'\'';' \
      '?>' > /var/www/html/pluck/data/settings/pass.php; \
    printf '%s\n' \
      '/data/settings/token.php' \
      '/data/settings/install.dat' \
      '/data/settings/options.php' \
      '/data/settings/themepref.php' \
      '/data/settings/loginattempt_*.php' \
      '/data/settings/pages/*' \
      '/data/settings/modules/*' \
      > /var/www/html/pluck/.gitignore; \
    git -C /var/www/html/pluck add -A; \
    git -C /var/www/html/pluck commit -m "Add GreenHorn site configuration"; \
    git -C /var/www/html/pluck remote add origin \
      http://127.0.0.1:3000/GreenAdmin/GreenHorn.git; \
    GITEA_USERNAME=GreenAdmin GITEA_PASSWORD="$GITEA_ADMIN_PASSWORD" \
      GIT_ASKPASS=/opt/greenhorn/scripts/git-askpass.sh GIT_TERMINAL_PROMPT=0 \
      timeout 90 git -c http.extraHeader="Host: greenhorn.ttp:3000" -C /var/www/html/pluck push -u origin main; \
    kill "$GITEA_PID"; \
    wait "$GITEA_PID" || true; \
    trap - EXIT; \
    rm -rf /var/www/html/pluck/.git /tmp/gitea-seed.log; \
    unset GITEA_ADMIN_PASSWORD GITEA_USERNAME GITEA_PASSWORD; \
    chown -R root:root /var/www/html/pluck; \
    mkdir -p /var/www/html/pluck/data/settings/pages \
      /var/www/html/pluck/data/settings/modules \
      /var/www/html/pluck/data/modules /var/www/html/pluck/data/trash \
      /var/www/html/pluck/images /var/www/html/pluck/files; \
    chown -R www-data:www-data /var/www/html/pluck/data/settings \
      /var/www/html/pluck/data/modules /var/www/html/pluck/data/trash \
      /var/www/html/pluck/images /var/www/html/pluck/files; \
    chmod 0777 /var/www/html/pluck/data/settings \
      /var/www/html/pluck/data/settings/pages \
      /var/www/html/pluck/data/settings/modules \
      /var/www/html/pluck/data/modules /var/www/html/pluck/data/trash \
      /var/www/html/pluck/images /var/www/html/pluck/files; \
    cd /var/www/html/pluck; \
    runuser -u www-data -- php /opt/greenhorn/scripts/seed_pluck.php; \
    chown root:www-data /opt/greenhorn/flags/web.txt; \
    chmod 0640 /opt/greenhorn/flags/web.txt; \
    rm -f /opt/greenhorn/scripts/seed_pluck.php /opt/greenhorn/scripts/git-askpass.sh; \
    chown -R git:git /var/lib/gitea; \
    nginx -t; \
    php-fpm7.4 -t; \
    rm -rf /var/lib/apt/lists/* /tmp/*

EXPOSE 80 3000
STOPSIGNAL SIGTERM
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=5 CMD ["/opt/greenhorn/scripts/healthcheck.sh"]
ENTRYPOINT ["/opt/greenhorn/scripts/entrypoint.sh"]
