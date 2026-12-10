# syntax=docker/dockerfile:1.7
FROM ubuntu:22.04 AS artifacts
ENV DEBIAN_FRONTEND=noninteractive
RUN set -eux; apt-get update; apt-get install -y --no-install-recommends ca-certificates curl tar git python3; rm -rf /var/lib/apt/lists/*
ARG JOOMLA_URL="https://downloads.joomla.org/cms/joomla4/4-2-6/Joomla_4.2.6-Stable-Full_Package.tar.gz?format=gz"
RUN set -eux; mkdir -p /opt/artifacts/joomla; curl --fail --location --retry 3 --output /tmp/joomla.tar.gz "$JOOMLA_URL"; echo 'e01705da3de1a541d2b3c07791968e01  /tmp/joomla.tar.gz' | md5sum -c -; tar -xzf /tmp/joomla.tar.gz -C /opt/artifacts/joomla; rm -f /tmp/joomla.tar.gz

COPY scripts/prepare-landing.py /tmp/prepare-landing.py
ARG LANDING_COMMIT=a836d9c332147480833623df45ee0a7470f7160f
RUN set -eux; \
    git clone https://github.com/doniyor1819/esigned-html.git /opt/artifacts/landing; \
    git -C /opt/artifacts/landing checkout --detach "$LANDING_COMMIT"; \
    test "$(git -C /opt/artifacts/landing rev-parse HEAD)" = "$LANDING_COMMIT"; \
    git clone --depth 1 --branch 2.3.4 https://github.com/OwlCarousel2/OwlCarousel2.git /tmp/owl; \
    test "$(git -C /tmp/owl rev-parse HEAD)" = "af851f9b567630d115930abd5480ffebccc72372"; \
    cp /tmp/owl/dist/assets/owl.carousel.min.css /opt/artifacts/landing/css/owl.carousel.min.css; \
    cp /tmp/owl/dist/owl.carousel.min.js /opt/artifacts/landing/js/owl.carousel.min.js; \
    python3 /tmp/prepare-landing.py /opt/artifacts/landing; \
    rm -rf /opt/artifacts/landing/.git /tmp/owl

FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN set -eux; apt-get update; apt-get install -y --no-install-recommends nginx mariadb-server mariadb-client php8.1-fpm php8.1-cli php8.1-mysql php8.1-xml php8.1-mbstring php8.1-curl php8.1-zip php8.1-gd php8.1-intl curl procps; rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb /var/log/apt/* /var/log/dpkg.log; mkdir -p /var/www/dev.devvortex.test /var/www/devvortex.test /run/php /var/lib/devvortex

COPY --from=artifacts --chown=www-data:www-data /opt/artifacts/joomla/ /var/www/dev.devvortex.test/
# The official Joomla distribution ships robots.txt.dist; a normal site exposes it as robots.txt.
COPY --from=artifacts --chown=root:www-data /opt/artifacts/joomla/robots.txt.dist /var/www/dev.devvortex.test/robots.txt
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY --from=artifacts /opt/artifacts/landing/ /var/www/devvortex.test/
COPY site/contact.php /var/www/devvortex.test/contact.php
COPY flags/user.txt /tmp/devvortex-user.txt
COPY scripts/start.sh /usr/local/bin/start-lab
COPY scripts/healthcheck.sh /usr/local/bin/healthcheck.sh
RUN set -eux; chmod 755 /usr/local/bin/start-lab /usr/local/bin/healthcheck.sh; install -d -o www-data -g www-data -m 0750 /home/www-data; install -d -o www-data -g www-data -m 0700 /var/lib/devvortex; php -l /var/www/devvortex.test/contact.php; install -o www-data -g www-data -m 0400 /tmp/devvortex-user.txt /home/www-data/user.txt; rm -f /tmp/devvortex-user.txt; rm -rf /usr/share/doc/* /usr/share/man/* /usr/share/info/* /usr/share/lintian/* /var/cache/man/* /tmp/*

EXPOSE 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=120s --retries=3 CMD ["/usr/local/bin/healthcheck.sh"]
ENTRYPOINT ["/usr/local/bin/start-lab"]
