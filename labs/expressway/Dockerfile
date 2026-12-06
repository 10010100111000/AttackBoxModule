# Build both source-backed sudo versions independently. Do not replace these
# with the distribution package: the two versions are distinct learning targets.
FROM debian:trixie-slim AS sudo-build
ENV DEBIAN_FRONTEND=noninteractive
ARG SUDO_13_SHA=4e0de8d55325d103b9ab0e9f88aeb320ce64d6d6
ARG SUDO_17_SHA=84e7ca6752a2d3a32452adee177d1f57421dd814

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential ca-certificates git libpam0g-dev libssl-dev \
      libaudit-dev libselinux1-dev zlib1g-dev pkg-config \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    mkdir -p /src/sudo13 /out; \
    git -C /src/sudo13 init; \
    git -C /src/sudo13 remote add origin https://github.com/sudo-project/sudo.git; \
    git -C /src/sudo13 fetch --depth=1 origin "$SUDO_13_SHA"; \
    git -C /src/sudo13 checkout --detach FETCH_HEAD; \
    test "$(git -C /src/sudo13 rev-parse HEAD)" = "$SUDO_13_SHA"; \
    cd /src/sudo13; \
    ./configure \
      --prefix=/usr \
      --sysconfdir=/etc \
      --with-plugindir=/usr/libexec/sudo \
      --with-sudoers-file=/etc/sudoers \
      --with-rundir=/run/sudo \
      --with-pam \
      --with-logfac=authpriv \
      --disable-nls; \
    make -j2; \
    make install DESTDIR=/out

RUN set -eux; \
    mkdir -p /src/sudo17; \
    git -C /src/sudo17 init; \
    git -C /src/sudo17 remote add origin https://github.com/sudo-project/sudo.git; \
    git -C /src/sudo17 fetch --depth=1 origin "$SUDO_17_SHA"; \
    git -C /src/sudo17 checkout --detach FETCH_HEAD; \
    test "$(git -C /src/sudo17 rev-parse HEAD)" = "$SUDO_17_SHA"; \
    cd /src/sudo17; \
    ./configure \
      --prefix=/usr/local \
      --sysconfdir=/usr/local/etc \
      --with-plugindir=/usr/local/libexec/sudo \
      --with-sudoers-file=/etc/sudoers \
      --with-rundir=/run/sudo \
      --with-pam \
      --with-logfac=authpriv \
      --disable-nls; \
    make -j2; \
    make install DESTDIR=/out; \
    mkdir -p /out/etc /out/usr/local/etc; \
    printf '%s\n' \
      'Plugin sudoers_policy /usr/libexec/sudo/sudoers.so' \
      'Plugin sudoers_io /usr/libexec/sudo/sudoers.so' \
      'Plugin sudoers_audit /usr/libexec/sudo/sudoers.so' \
      > /out/etc/sudo.conf; \
    printf '%s\n' \
      'Plugin sudoers_policy /usr/local/libexec/sudo/sudoers.so' \
      'Plugin sudoers_io /usr/local/libexec/sudo/sudoers.so' \
      'Plugin sudoers_audit /usr/local/libexec/sudo/sudoers.so' \
      > /out/usr/local/etc/sudo.conf

FROM debian:trixie-slim
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC

RUN set -eux; \
    printf '%s\n' '#!/bin/sh' 'exit 101' > /usr/sbin/policy-rc.d; \
    chmod 0755 /usr/sbin/policy-rc.d; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      bash ca-certificates curl gcc libc6-dev \
      openssh-server strongswan strongswan-starter \
      libstrongswan-standard-plugins libcharon-extra-plugins \
      tftpd-hpa squid procps iproute2 netcat-openbsd; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*; \
    rm -f /usr/sbin/policy-rc.d; \
    useradd --uid 1001 --create-home --home-dir /home/ike --shell /bin/bash ike; \
    install -d -o root -g root -m 0755 /run/sshd /run/sudo /srv/tftp /var/log/squid; \
    install -d -o root -g root -m 0755 /etc/squid

COPY --from=sudo-build /out/usr/ /usr/
COPY --from=sudo-build /out/etc/sudo.conf /etc/sudo.conf
COPY --from=sudo-build /out/usr/local/etc/sudo.conf /usr/local/etc/sudo.conf
COPY config/ipsec.conf /etc/ipsec.conf
COPY config/ipsec.secrets /etc/ipsec.secrets
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers /etc/sudoers
COPY assets/ciscortr.cfg /srv/tftp/ciscortr.cfg
COPY assets/squid-access.log /var/log/squid/access.log.1
COPY flags/user.txt /home/ike/user.txt
COPY flags/root.txt /root/root.txt
COPY scripts/entrypoint.sh /usr/local/bin/expressway-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/expressway-healthcheck

RUN set -eux; \
    echo 'ike:freakingrockstarontheroad' | chpasswd; \
    chown root:ike /home/ike/user.txt; \
    chmod 0640 /home/ike/user.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    chmod 0600 /etc/ipsec.secrets; \
    chmod 0440 /etc/sudoers; \
    chmod 0755 /usr/local/bin/expressway-entrypoint /usr/local/bin/expressway-healthcheck; \
    chown root:root /usr/bin/sudo /usr/local/bin/sudo; \
    chmod 4755 /usr/bin/sudo /usr/local/bin/sudo; \
    /usr/bin/sudo -V | grep -q '1.9.13p3'; \
    /usr/local/bin/sudo -V | grep -q '1.9.17'; \
    visudo -cf /etc/sudoers; \
    sshd -t; \
    ipsec --version >/dev/null

EXPOSE 22/tcp 69/udp 500/udp 4500/udp
HEALTHCHECK --interval=15s --timeout=6s --start-period=30s --retries=5 CMD ["/usr/local/bin/expressway-healthcheck"]
ENTRYPOINT ["/usr/local/bin/expressway-entrypoint"]
