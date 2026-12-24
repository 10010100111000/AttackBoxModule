FROM --platform=linux/amd64 node:22.20.0-alpine3.22@sha256:dbcedd8aeab47fbc0f4dd4bffa55b7c3c729a707875968d467aaaea42d6225af AS dependencies
RUN apk add --no-cache python3 make g++ sqlite-dev
ENV npm_config_build_from_source=true
WORKDIR /app
COPY upstream/web_armaxis/challenge/package.json ./package.json
RUN npm install --omit=dev --no-audit --no-fund
WORKDIR /email
COPY upstream/web_armaxis/email-app/package.json ./package.json
RUN npm install --omit=dev --no-audit --no-fund

FROM --platform=linux/amd64 node:22.20.0-alpine3.22@sha256:dbcedd8aeab47fbc0f4dd4bffa55b7c3c729a707875968d467aaaea42d6225af
ENV NODE_ENV=production
RUN apk add --no-cache supervisor apache2-utils curl ca-certificates libstdc++ sqlite-libs \
    && curl -fsSL https://github.com/mailhog/MailHog/releases/download/v1.0.1/MailHog_linux_amd64 -o /MailHog_linux_amd64 \
    && test "$(wc -c < /MailHog_linux_amd64)" -eq 13367472 \
    && chmod 0755 /MailHog_linux_amd64

COPY upstream/web_armaxis/challenge/ /app/
COPY upstream/web_armaxis/email-app/ /email/
COPY --from=dependencies /app/node_modules/ /app/node_modules/
COPY --from=dependencies /email/node_modules/ /email/node_modules/
COPY upstream/web_armaxis/config/supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY vendor/bootstrap-5.3.0/bootstrap.bundle.min.js /app/static/bootstrap.bundle.min.js
COPY scripts/healthcheck.js /healthcheck.js
COPY flags/web.txt /flag.txt

RUN set -eux; \
    sed -i 's/admin@armaxis\.htb/admin@armaxis.ttp/g' /app/database.js; \
    sed -i 's/test@email\.htb/test@armaxis.ttp/g' /email/routes/index.js /email/views/home.html; \
    sed -i 's#https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js#/static/bootstrap.bundle.min.js#g' /app/views/layout.html; \
    mkdir -p /var/mail; \
    RANDOM_VALUE="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"; \
    htpasswd -nbBC 10 test "$RANDOM_VALUE" > /mailhog-auth; \
    printf '%s' "$RANDOM_VALUE" > /email/password.txt; \
    chmod 0400 /mailhog-auth /email/password.txt /flag.txt; \
    chown root:root /flag.txt

EXPOSE 1337 8080
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=6 \
  CMD /bin/sh -c 'curl -fsS http://127.0.0.1:1337/ >/dev/null && curl -fsS http://127.0.0.1:8080/ >/dev/null && curl -fsS -u "test:$(cat /email/password.txt)" "http://127.0.0.1:9000/api/v2/messages?limit=1" >/dev/null && node /healthcheck.js'
CMD ["supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
