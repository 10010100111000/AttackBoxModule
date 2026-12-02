FROM php:8.2-apache-bookworm
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends curl netcat-traditional python3 ca-certificates \
    && update-alternatives --set nc /bin/nc.traditional \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /home/www-data \
    && chown www-data:www-data /home/www-data
COPY site/index.php /var/www/html/index.php
COPY site/style.css /var/www/html/style.css
COPY scripts/entrypoint.sh /usr/local/bin/down-entrypoint
COPY flags/user.txt /home/www-data/user.txt
RUN chmod 0755 /usr/local/bin/down-entrypoint \
    && chmod 0644 /var/www/html/index.php /var/www/html/style.css \
    && chown www-data:www-data /home/www-data/user.txt \
    && chmod 0400 /home/www-data/user.txt \
    && sed -i 's/^Listen 80$/Listen 80/' /etc/apache2/ports.conf
EXPOSE 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=15s --retries=3 \
  CMD ["curl","-fsS","http://127.0.0.1/index.php"]
ENTRYPOINT ["/usr/local/bin/down-entrypoint"]
CMD ["apache2-foreground"]
