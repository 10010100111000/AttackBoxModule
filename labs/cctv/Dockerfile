# syntax=docker/dockerfile:1.7
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

ARG ZM_TAG=1.37.63
ARG ZM_COMMIT=a24fbe4574b42804167fc9686d7d96d8091c67f0
ARG MOTION_TAG=release-4.7.1
ARG MOTION_SHA256=c99cdf5ff06361092187e3ad7868ef0240d80a8e0638a89f9e3a0581566034cd
ARG MOTIONEYE_TAG=0.43.1b4
ARG MOTIONEYE_COMMIT=616a5b198f77f97a08f2f2b954dcb1c0428431fb
ARG MEDIAMTX_VERSION=v1.12.3


SHELL ["/bin/bash", "-o", "pipefail", "-c"]

COPY config/ /opt/cctv/config/
COPY scripts/ /opt/cctv/scripts/
COPY flags/ /opt/cctv/flags/
COPY site/ /var/www/securevision/

RUN --mount=type=bind,source=vendor,target=/tmp/cctv-vendor,ro \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d \
 && chmod 0755 /usr/sbin/policy-rc.d \
 && timeout 900 apt-get update \
 && timeout 900 apt-get install -y --no-install-recommends \
      apache2 mysql-server passwd supervisor openssh-server tcpdump libcap2-bin \
      iproute2 net-tools procps util-linux fdisk v4l-utils curl ca-certificates \
      ffmpeg python3 python3-venv python3-reportlab libfreetype6-dev zlib1g-dev libwebp-dev php8.3 php8.3-cli php8.3-mysql php8.3-gd \
      php8.3-apcu php8.3-xml php8.3-curl php8.3-intl php8.3-mbstring php8.3-zip \
      libapache2-mod-php8.3 libavcodec-dev libavdevice-dev libavformat-dev \
      libavutil-dev libswresample-dev libswscale-dev libbz2-dev \
      libcurl4-openssl-dev libjpeg-turbo8-dev libturbojpeg0-dev libpcre2-dev \
      default-libmysqlclient-dev libgnutls28-dev libjwt-dev libpolkit-gobject-1-dev libv4l-dev libvlc-dev \
      libvlccore-dev libdate-manip-perl libdbd-mysql-perl \
      libphp-serialization-perl libsys-mmap-perl libwww-perl libdata-uuid-perl \
      libssl-dev libcrypt-eksblowfish-perl libdata-entropy-perl libvncserver-dev \
      libgsoap-dev gsoap libmosquittopp-dev nlohmann-json3-dev libnetpbm10-dev \
      libmime-lite-perl libmime-tools-perl libarchive-tar-perl libarchive-zip-perl \
      libdevice-serialport-perl libmodule-load-perl libjson-maybexs-perl \
      libnet-sftp-foreign-perl libio-pty-perl libexpect-perl libdata-dump-perl \
      libclass-std-fast-perl libsoap-wsdl-perl libio-socket-multicast-perl \
      libdigest-sha-perl libsys-cpu-perl libsys-meminfo-perl \
      libnumber-bytes-human-perl libfile-slurp-perl libdatetime-perl \
      liburi-encode-perl libio-socket-ssl-perl libimage-info-perl \
      libio-interface-perl libmodule-load-conditional-perl libnet-ssleay-perl \
 && command -v usermod \
 && getent group mysql \
 && id www-data \
 && usermod -aG mysql www-data \
 && bash /opt/cctv/scripts/build-components.sh \
 && manual_packages="" \
 && while IFS= read -r package; do \
      case "$package" in \
        *-dev|*-dev:*|build-essential|cmake|cmake-data|git|git-man|pkg-config|pkgconf|python3-dev|python3-pip|python3-pip-whl|python3-setuptools-whl|python3-wheel-whl|python3-venv|python3.12-venv|python3-setuptools|python3-wheel|gcc|gcc-*|g++|g++-*|cpp|cpp-*|binutils|binutils-*|make|dpkg-dev|wget|unzip) ;; \
        *) manual_packages="$manual_packages $package" ;; \
      esac; \
    done < <(dpkg-query -W -f='${binary:Package}\n') \
 && if [ -n "$manual_packages" ]; then apt-mark manual $manual_packages >/dev/null; fi \
 && dev_packages="$(dpkg-query -W -f='${binary:Package}\n' | grep -E -- '-dev(:[^[:space:]]+)?$' || true)" \
 && purge_packages="" \
 && for package in build-essential cmake cmake-data git git-man pkg-config pkgconf python3-dev python3-pip python3-pip-whl python3-setuptools-whl python3-wheel-whl python3-venv python3.12-venv python3-setuptools python3-wheel gcc g++ cpp binutils make dpkg-dev wget unzip; do \
      if dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null | grep -qx installed; then purge_packages="$purge_packages $package"; fi; \
    done \
 && if [ -n "$dev_packages" ] || [ -n "$purge_packages" ]; then apt-get purge -y $dev_packages $purge_packages; fi \
 && timeout 600 apt-get autoremove --purge -y \
 && rm -f /usr/sbin/policy-rc.d \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /root/.cache

RUN groupadd --gid 2000 mark \
 && useradd --uid 2000 --gid 2000 --create-home --shell /bin/bash mark \
 && usermod -aG cdrom,dip,plugdev mark \
 && groupadd --gid 2001 sa_mark \
 && useradd --uid 2001 --gid 2001 --create-home --shell /bin/sh sa_mark \
 && groupadd --gid 2005 video-service \
 && useradd --uid 2005 --gid 2005 --home-dir /opt/video --no-create-home --shell /usr/sbin/nologin video \
 && mkdir -p /run/sshd /run/zm /run/motioneye /var/run/mysqld \
      /var/log/zm /var/log/motioneye /var/cache/zoneminder \
      /var/lib/zoneminder /var/lib/motioneye /var/lib/cctv \
      /var/tmp/zm /opt/video/backups /home/mark/.ssh \
 && chown -R mysql:mysql /var/lib/mysql /var/run/mysqld \
 && chown -R www-data:www-data /var/lib/zoneminder /var/cache/zoneminder /var/log/zm /run/zm \
 && chown -R root:root /opt/video \
 && install -d -o root -g root -m 0755 /opt/video/backups \
 && install -o video -g video-service -m 0644 /dev/null /opt/video/backups/server.log \
 && chmod 0755 /opt/video /opt/video/backups \
 && chmod 0644 /opt/cctv/config/motion.conf \
 && chmod 0600 /opt/cctv/config/supervisord.conf \
 && chmod 0700 /opt/cctv/scripts/entrypoint.sh /opt/cctv/scripts/mysql-runner.sh /opt/cctv/scripts/zoneminder-runner.sh /opt/cctv/scripts/motioneye-runner.sh /opt/cctv/scripts/seed-motioneye.py \
 && chmod 0600 /opt/cctv/scripts/seed-zone-minder.sql /opt/cctv/config/supervisord.conf \
 && chmod 0755 /opt/cctv/scripts/healthcheck.sh \
 && setcap cap_net_raw=eip /usr/bin/tcpdump \
 && install -m 0644 /opt/cctv/config/securevision.conf /etc/apache2/sites-available/securevision.conf \
 && a2enmod cgi rewrite headers \
 && a2enconf zoneminder \
 && a2dissite 000-default \
 && a2ensite securevision \
 && ln -sf /opt/cctv/config/sshd_config /etc/ssh/sshd_config \
 && install -m 0644 /opt/cctv/config/mediamtx.yml /etc/mediamtx.yml \
 && install -m 0600 /opt/cctv/config/supervisord.conf /etc/supervisor/conf.d/cctv.conf \
 && install -m 0700 /opt/cctv/scripts/entrypoint.sh /usr/local/sbin/cctv-entrypoint \
 && install -m 0700 /opt/cctv/scripts/mysql-runner.sh /usr/local/sbin/cctv-mysql-runner \
 && install -m 0700 /opt/cctv/scripts/zoneminder-runner.sh /usr/local/sbin/cctv-zoneminder-runner \
 && install -m 0700 /opt/cctv/scripts/motioneye-runner.sh /usr/local/sbin/cctv-motioneye-runner \
 && install -m 0755 /opt/cctv/scripts/healthcheck.sh /usr/local/sbin/cctv-healthcheck \
 && install -m 0600 /opt/cctv/scripts/seed-zone-minder.sql /opt/cctv/seed-zone-minder.sql \
 && install -m 0600 /opt/cctv/scripts/seed-motioneye.py /opt/cctv/seed-motioneye.py \
 && install -m 0644 /opt/cctv/scripts/protocol_server.py /opt/cctv/protocol_server.py \
 && install -m 0644 /opt/cctv/scripts/protocol_client.py /opt/cctv/protocol_client.py \
 && install -m 0644 /opt/cctv/scripts/http_404.py /opt/cctv/http_404.py \
 && install -m 0644 /opt/cctv/scripts/securevision-staff-announcement.py /opt/cctv/securevision-staff-announcement.py \
 && chmod 0700 /opt/cctv/flags \
 && chown -R root:root /opt/cctv \
 && chown -R www-data:www-data /var/www/securevision \
 && chmod 0640 /etc/zm/zm.conf \
 && chown root:www-data /etc/zm/zm.conf

RUN printf 'upload_max_filesize=16M\npost_max_size=16M\nmax_file_uploads=20\ndate.timezone=UTC\n' > /etc/php/8.3/apache2/conf.d/99-cctv.ini \
 && printf 'upload_max_filesize=16M\npost_max_size=16M\ndate.timezone=UTC\n' > /etc/php/8.3/cli/conf.d/99-cctv.ini \
 && php -r 'echo PHP_VERSION, PHP_EOL;' \
 && python3 /opt/cctv/securevision-staff-announcement.py /home/sa_mark/'SecureVision Staff Announcement.pdf' \
 && chown sa_mark:sa_mark /home/sa_mark/'SecureVision Staff Announcement.pdf' \
 && chmod 0644 /home/sa_mark/'SecureVision Staff Announcement.pdf' \
 && chown mark:mark /home/mark/.ssh \
 && chmod 0700 /home/mark/.ssh \
 && touch /home/mark/.ssh/authorized_keys \
 && chown mark:mark /home/mark/.ssh/authorized_keys \
 && chmod 0600 /home/mark/.ssh/authorized_keys

LABEL ctf.name="CCTV" \
      ctf.slug="cctv" \
      ctf.description="SecureVision CCTV monitoring environment with ZoneMinder SQL injection, live packet capture and motionEye command injection" \
      ctf.difficulty="easy" \
      ctf.category="web" \
      ctf.challenge_type="ctf" \
      ctf.ports="22,80" \
      ctf.stack="zoneminder,motioneye,motion,mysql"

EXPOSE 22 80
HEALTHCHECK --interval=10s --timeout=12s --start-period=120s --retries=12 CMD ["/usr/local/sbin/cctv-healthcheck"]
ENTRYPOINT ["/usr/local/sbin/cctv-entrypoint"]
