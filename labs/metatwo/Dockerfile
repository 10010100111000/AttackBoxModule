FROM php:8.0.24-fpm-bullseye

ARG WORDPRESS_VERSION=5.6.2
ARG WORDPRESS_SHA1=8d19761595182c25d107813b55b911a22e7c809b
ARG WORDPRESS_SHA512=5602104cdaaaf354f0b24782ceb0b32b8a8af5e4a9d698376a9ac263bc77f0c5d461d40587e0010e63e97c3d415db6ad3aead6069bba5ebcba03e783fbacbb69
ARG BOOKINGPRESS_VERSION=1.0.10
ARG BOOKINGPRESS_SHA256=81fa8ee3a1b9f1df8bfbcc78799f33eb1ad673be8811d8610e7856daa73716fb
ARG TWENTY_TWENTYONE_VERSION=1.1
ARG TWENTY_TWENTYONE_SHA256=aed89428f37a9bf2e0054ca5918bfae5f186f1aaf4cea56fd90792a108fcd68f
ARG WP_CLI_VERSION=2.10.0
ARG WP_CLI_SHA512=c243265be520cd906f6dac767b56bb4e7dae9b6308db32b7e45ed8adbacad97bce987fd69b019d25478f394f0082404a0f44a93416f5e4d943cb32fd08f1feac
ARG PHPMAILER_COMMIT=9400f305a898f194caff5521f64e5dfa926626f3

ENV DEBIAN_FRONTEND=noninteractive \
    METATWO_JNELSON_PASSWORD=Cb4_JmWM8zUZWMu@Ys \
    METATWO_ROOT_PASSWORD=p7qfAZt4_A1xo_0x \
    METATWO_FTP_USER=metapress.htb \
    METATWO_FTP_PASSWORD=9NYS_ii@FyL_p5M2NvJ \
    METATWO_MAILER_USER=jnelson@metapress.htb \
    METATWO_MAILER_PASSWORD=Cb4_JmWM8zUZWMu@Ys \
    METATWO_PASSPIE_PASSWORD=blink182 \
    METATWO_WP_ADMIN_PASSWORD=MetaTwoAdmin-LocalOnly-2026 \
    METATWO_WP_MANAGER_PASSWORD=partylikearockstar
# Bullseye is archived; use its frozen archive rather than stale security mirrors.
RUN set -eux; \
    printf 'deb http://archive.debian.org/debian bullseye main\ndeb http://archive.debian.org/debian-security bullseye-security main\n' > /etc/apt/sources.list; \
    rm -f /etc/apt/sources.list.d/*; \
    apt-get -o Acquire::Check-Valid-Until=false update; \
    apt-get install -y --no-install-recommends \
      nginx mariadb-server proftpd-basic openssh-server supervisor curl ca-certificates unzip \
      libxml2-dev libcurl4-openssl-dev libssl-dev libzip-dev libpng-dev libjpeg62-turbo-dev \
      python3 python3-pip gnupg default-mysql-client libgpgme-dev python3-venv; \
    docker-php-ext-configure gd --with-jpeg; \
    docker-php-ext-install -j"$(nproc)" mysqli pdo_mysql xml curl zip gd exif ftp; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL "https://wordpress.org/wordpress-${WORDPRESS_VERSION}.tar.gz" -o /tmp/wp.tgz; \
    echo "${WORDPRESS_SHA1}  /tmp/wp.tgz" | sha1sum -c -; \
    echo "${WORDPRESS_SHA512}  /tmp/wp.tgz" | sha512sum -c -; \
    tar -xzf /tmp/wp.tgz -C /var/www; \
    mkdir -p /var/www/metapress.htb; \
    mv /var/www/wordpress /var/www/metapress.htb/blog; \
    rm /tmp/wp.tgz; \
    curl -fsSL "https://downloads.wordpress.org/plugin/bookingpress-appointment-booking.${BOOKINGPRESS_VERSION}.zip" -o /tmp/bookingpress.zip; \
    echo "${BOOKINGPRESS_SHA256}  /tmp/bookingpress.zip" | sha256sum -c -; \
    unzip -q /tmp/bookingpress.zip -d /var/www/metapress.htb/blog/wp-content/plugins; \
    rm /tmp/bookingpress.zip; \
    curl -fsSL "https://downloads.wordpress.org/theme/twentytwentyone.${TWENTY_TWENTYONE_VERSION}.zip" -o /tmp/twentytwentyone.zip; \
    echo "${TWENTY_TWENTYONE_SHA256}  /tmp/twentytwentyone.zip" | sha256sum -c -; \
    unzip -oq /tmp/twentytwentyone.zip -d /var/www/metapress.htb/blog/wp-content/themes; \
    rm /tmp/twentytwentyone.zip; \
    test -f /var/www/metapress.htb/blog/wp-content/themes/twentytwentyone/style.css

# WordPress media uploads must accept realistic WAV files. Keep PHP and nginx
# upload limits aligned so the genuine media-processing path is reachable.
RUN printf 'upload_max_filesize=16M\npost_max_size=16M\nmax_file_uploads=20\n' > /usr/local/etc/php/conf.d/metatwo-uploads.ini

RUN set -eux; \
    mkdir -p /opt/metatwo; \
    curl -fsSL "https://github.com/PHPMailer/PHPMailer/archive/${PHPMAILER_COMMIT}.tar.gz" -o /tmp/phpmailer.tar.gz; \
    tar -xzf /tmp/phpmailer.tar.gz -C /tmp; \
    mv "/tmp/PHPMailer-${PHPMAILER_COMMIT}" /opt/metatwo/PHPMailer; \
    rm /tmp/phpmailer.tar.gz; \
    test -f /opt/metatwo/PHPMailer/src/PHPMailer.php; \
    test -f /opt/metatwo/PHPMailer/LICENSE

ARG PASSPIE_VERSION=1.6.1
ARG PASSPIE_WHEEL_SHA256=83d0485303c7f72305c6e3ea0dc93d8a48c2b4c3287f2aca5914a80530171279
RUN set -eux; \
    python3 -m venv /opt/metatwo-tools; \
    /opt/metatwo-tools/bin/pip download --no-deps --only-binary=:all: --dest /tmp "passpie==${PASSPIE_VERSION}"; \
    echo "${PASSPIE_WHEEL_SHA256}  /tmp/passpie-${PASSPIE_VERSION}-py2.py3-none-any.whl" | sha256sum -c -; \
    /opt/metatwo-tools/bin/pip install --no-cache-dir "/tmp/passpie-${PASSPIE_VERSION}-py2.py3-none-any.whl"; \
    rm -f "/tmp/passpie-${PASSPIE_VERSION}-py2.py3-none-any.whl"; \
    ln -s /opt/metatwo-tools/bin/passpie /usr/local/bin/passpie
RUN curl -fsSL https://github.com/wp-cli/wp-cli/releases/download/v${WP_CLI_VERSION}/wp-cli-${WP_CLI_VERSION}.phar -o /usr/local/bin/wp \
 && echo "${WP_CLI_SHA512}  /usr/local/bin/wp" | sha512sum -c - \
 && chmod 0755 /usr/local/bin/wp
COPY flags /opt/metatwo/flags
COPY config/proftpd.conf /etc/proftpd/proftpd.conf
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/supervisord.conf /etc/supervisor/conf.d/metatwo.conf
COPY scripts/entrypoint.sh /usr/local/sbin/metatwo-entrypoint
COPY scripts/healthcheck.sh /usr/local/sbin/metatwo-healthcheck
COPY scripts/runtime_checks.sh /usr/local/sbin/metatwo-runtime-checks
COPY scripts/seed.sh /usr/local/sbin/metatwo-seed
RUN chmod 0755 /usr/local/sbin/metatwo-entrypoint /usr/local/sbin/metatwo-healthcheck /usr/local/sbin/metatwo-seed /usr/local/sbin/metatwo-runtime-checks \
 && mkdir -p /run/sshd /run/php /var/run/mysqld \
 && chown -R www-data:www-data /var/www/metapress.htb/blog \
 && chown mysql:mysql /var/run/mysqld

# ProFTPD uses a fixed passive data-port range; publish it alongside FTP control.
# Deployment must map these ports as well when clients connect from outside Docker.
EXPOSE 21 22 80 30000-30009
HEALTHCHECK --interval=10s --timeout=5s --start-period=45s --retries=8 CMD ["/usr/local/sbin/metatwo-healthcheck"]
ENTRYPOINT ["/usr/local/sbin/metatwo-entrypoint"]
