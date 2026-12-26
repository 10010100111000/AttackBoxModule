# shoppy training lab: code/config layer on the frozen dependency base image.
# Dependencies live in Dockerfile.base, published to GHCR and pinned by digest;
# rebuilding this file never reinstalls packages from upstream.
FROM ghcr.io/10010100111000/shoppy-base@sha256:57bcb041164c82ea843537abbf010aa8b56b6214ba2658f89745c448f2f3e7db AS runtime
COPY app/ /home/jaeger/ShoppyApp/app/
COPY public/ /home/jaeger/ShoppyApp/public/
COPY scripts/seed.js /home/jaeger/ShoppyApp/scripts/seed.js
COPY config/nginx.conf /etc/nginx/conf.d/default.conf
COPY flags/ /opt/shoppy/flags/
COPY scripts/entrypoint.sh /usr/local/sbin/shoppy-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/shoppy-healthcheck

RUN chmod 700 /opt/shoppy/flags /opt/shoppy/flags/releases \
  && chmod 600 /opt/shoppy/flags/manifest.json /opt/shoppy/flags/releases/1.0.0.json \
  && chown -R jaeger:jaeger /home/jaeger/ShoppyApp \
  && chown jaeger:jaeger /var/lib/shoppy/exports \
  && chmod 700 /var/lib/shoppy/exports \
  && chmod 750 /usr/local/sbin/shoppy-entrypoint /usr/local/sbin/shoppy-healthcheck \
  && nginx -t \
  && nginx -v 2>&1 | grep -F "nginx/1.23.1"

EXPOSE 80
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=6 CMD /usr/local/sbin/shoppy-healthcheck
ENTRYPOINT ["/usr/local/sbin/shoppy-entrypoint"]
