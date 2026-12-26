# reset training lab: code/config layer on the frozen dependency base image.
# Dependencies live in Dockerfile.base, published to GHCR and pinned by digest;
# rebuilding this file never reinstalls packages from upstream.
FROM ghcr.io/10010100111000/reset-base@sha256:cbd33184e9a5e3652c83f7a851496275e48ff9dbe304801605566e9f5da98ca9 AS runtime
COPY app/ /var/www/html/
COPY config/ /opt/reset/config/
COPY scripts/ /opt/reset/scripts/
COPY flags/web.txt /opt/reset/web-flag.txt
COPY flags/user.txt /opt/reset/seed/user.txt
COPY flags/root.txt /opt/reset/seed/root.txt
COPY secrets/sadm-password /root/.sadm-password
RUN chmod 0755 /opt/reset/scripts/*.sh && \
    chmod 0600 /root/.sadm-password && \
    /opt/reset/scripts/build-setup.sh && \
    php -l /var/www/html/index.php && \
    php -l /var/www/html/reset_password.php && \
    php -l /var/www/html/dashboard.php && \
    php -l /var/www/html/private_34eee5d2/db.php && \
    php -l /opt/reset/scripts/init_db.php
EXPOSE 22 80 512 513 514
HEALTHCHECK --interval=20s --timeout=8s --start-period=45s --retries=5 CMD ["/opt/reset/scripts/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini","-g","--","/opt/reset/scripts/entrypoint.sh"]
