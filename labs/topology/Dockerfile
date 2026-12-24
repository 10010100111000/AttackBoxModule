FROM ubuntu:20.04@sha256:b39db7fc56971aac21dee02187e898db759c4f26b9b27b1d80b6ad32ff330c76
ENV DEBIAN_FRONTEND=noninteractive TZ=UTC
RUN set -eux; \
    apt_update() { \
      attempt=1; \
      while [ "$attempt" -le 5 ]; do \
        rm -rf /var/lib/apt/lists/*; \
        if [ "$#" -gt 1 ]; then \
          if output="$(apt-get update -o Dir::Etc::sourceparts=- -o Acquire::https::Verify-Peer=false -o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 2>&1)" && ! printf '%s\\n' "$output" | grep -Eiq 'failed to fetch|some index files failed|503 service unavailable|connection timed out|temporary failure resolving'; then \
            printf '%s\\n' "$output"; return 0; \
          fi; \
        else \
          if output="$(apt-get update -o Dir::Etc::sourceparts=- -o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 2>&1)" && ! printf '%s\\n' "$output" | grep -Eiq 'failed to fetch|some index files failed|503 service unavailable|connection timed out|temporary failure resolving'; then \
            printf '%s\\n' "$output"; return 0; \
          fi; \
        fi; \
        printf '%s\\n' "$output" >&2; \
        if [ "$attempt" -eq 5 ]; then return 1; fi; \
        sleep $((attempt * 5)); \
        attempt=$((attempt + 1)); \
      done; \
    }; \
    printf '%s\n' \
      'deb https://snapshot.ubuntu.com/ubuntu/20230610T000000Z focal main restricted universe multiverse' \
      'deb https://snapshot.ubuntu.com/ubuntu/20230610T000000Z focal-updates main restricted universe multiverse' \
      'deb https://snapshot.ubuntu.com/ubuntu/20230610T000000Z focal-backports main restricted universe multiverse' \
      'deb https://snapshot.ubuntu.com/ubuntu/20230610T000000Z focal-security main restricted universe multiverse' \
      > /etc/apt/sources.list; \
    apt_update 20230610T000000Z bootstrap; \
    apt-get install -y --no-install-recommends -o Dir::Etc::sourceparts=- -o Acquire::https::Verify-Peer=false -o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 ca-certificates; \
    apt_update 20230610T000000Z; \
    apt-get install -y --no-install-recommends -o Dir::Etc::sourceparts=- -o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 \
      apache2 \
      libapache2-mod-php \
      php-cli \
      imagemagick \
      ghostscript \
      e2fsprogs \
      texlive-latex-extra \
      texlive-fonts-recommended \
      gnuplot-nox \
      net-tools \
      cron \
      curl \
      tini \
      procps \
      perl \
      openssh-server=1:8.2p1-4ubuntu0.7 \
      openssh-client=1:8.2p1-4ubuntu0.7 \
      openssh-sftp-server=1:8.2p1-4ubuntu0.7; \
    fmtutil_output="$(SOURCE_DATE_EPOCH=1644883200 FORCE_SOURCE_DATE=1 fmtutil-sys --byfmt pdflatex 2>&1)"; \
    printf '%s\\n' "$fmtutil_output"; \
    printf '%s\\n' "$fmtutil_output" > /var/lib/texmf/web2c/pdftex/pdflatex-build.log; \
    printf '%s\\n' "$fmtutil_output" | grep -Fq 'preloaded format=pdflatex 2022.2.15'; \
    test "$(dpkg-query -W -f='${Version}' openssh-server)" = "1:8.2p1-4ubuntu0.7"; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    if [ -f /etc/ImageMagick-6/policy.xml ]; then sed -i '/pattern="PDF"/s/rights="none"/rights="read|write"/' /etc/ImageMagick-6/policy.xml; fi; \
    a2enmod php7.4; a2dissite 000-default; \
    groupadd --gid 1007 vdaisley; \
    useradd --uid 1007 --gid 1007 --create-home --home-dir /home/vdaisley --shell /bin/bash vdaisley; \
    printf 'vdaisley:calculus20\n' | chpasswd; \
    install -d -m 0755 /run/sshd /run/apache2 /var/www/html /var/www/latex/demo /var/www/latex/tempfiles /var/www/dev /var/www/stats/files /opt/gnuplot; \
    chmod 0733 /opt/gnuplot
COPY config/topology-vhosts.conf /etc/apache2/sites-available/topology.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/cron-topology /etc/cron.d/topology
COPY app/main/ /var/www/html/
COPY app/latex/ /var/www/latex/
COPY app/dev/ /var/www/dev/
COPY app/stats/ /var/www/stats/
COPY config/dev.htpasswd /var/www/dev/.htpasswd
COPY flags/web.txt /var/www/dev/verification.txt
COPY flags/user.txt /home/vdaisley/user.txt
COPY flags/root.txt /root/root.txt
COPY scripts/getdata.sh /opt/gnuplot/getdata.sh
COPY scripts/gnuplot/ /opt/gnuplot/
COPY scripts/entrypoint.sh /usr/local/bin/topology-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/topology-healthcheck
COPY scripts/build_topology_latex_demo.sh /usr/local/bin/build-topology-latex-demo
RUN set -eux; \
    chown -R root:root /var/www; \
    chown -R www-data:www-data /var/www/html; \
    find /var/www/html -type d -exec chmod 0775 {} +; find /var/www/html -type f -exec chmod 0664 {} +; \
    chown -R www-data:www-data /var/www/latex; chmod 0755 /var/www/latex; \
    find /var/www/latex -type f -exec chmod 0664 {} +; \
    chmod 0775 /var/www/latex/demo; chmod 0777 /var/www/latex/tempfiles; \
    chown -R www-data:www-data /var/www/dev; chown root:root /var/www/dev/verification.txt; \
    chmod 0644 /var/www/dev/.htaccess /var/www/dev/.htpasswd /var/www/dev/verification.txt; \
    chown -R root:root /opt/gnuplot; chmod 0733 /opt/gnuplot; chmod 0755 /opt/gnuplot/getdata.sh; chmod 0644 /opt/gnuplot/*.plt /opt/gnuplot/*.dat; \
    touch -d '2023-06-06 08:14:00 UTC' /opt/gnuplot/loadplot.plt /opt/gnuplot/networkplot.plt; \
    find /opt/gnuplot/loadplot.plt -mmin +300 >/dev/null; \
    find /opt/gnuplot/networkplot.plt -mmin +300 >/dev/null; \
    chmod 0644 /etc/cron.d/topology; \
    chown root:vdaisley /home/vdaisley/user.txt; chmod 0640 /home/vdaisley/user.txt; \
    chown root:root /root/root.txt; chmod 0600 /root/root.txt; \
    chmod 0755 /usr/local/bin/topology-entrypoint /usr/local/bin/topology-healthcheck; \
    a2ensite topology; apache2ctl configtest; php -l /var/www/latex/equation.php; \
    test -x /usr/bin/pdflatex; test -x /usr/bin/gnuplot; test -x /usr/bin/convert; test -x /usr/sbin/sshd
RUN set -eux; chmod 0755 /usr/local/bin/build-topology-latex-demo; \
    /usr/local/bin/build-topology-latex-demo; \
    chown -R www-data:www-data /var/www/latex; chmod 0755 /var/www/latex; \
    chmod 0664 /var/www/latex/example.png /var/www/latex/demo/*.png; chmod 0775 /var/www/latex/demo; chmod 0777 /var/www/latex/tempfiles; \
    test -s /var/www/latex/example.png; test -s /var/www/latex/demo/fraction.png; \
    test -s /var/www/latex/demo/greek.png; test -s /var/www/latex/demo/summ.png; \
    test -s /var/www/latex/demo/sqrt.png; \
    touch /var/www/stats/files/network.png; \
    gnuplot /opt/gnuplot/loadplot.plt; \
    chmod 0644 /var/www/stats/files/load.png /var/www/stats/files/network.png; \
    test -s /var/www/stats/files/load.png; \
    if command -v chattr >/dev/null 2>&1 && chattr +i /opt/gnuplot/getdata.sh 2>/dev/null; then chmod 0733 /opt/gnuplot; else chmod 1733 /opt/gnuplot; fi

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=90s --retries=5 CMD ["/usr/local/bin/topology-healthcheck"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/topology-entrypoint"]
