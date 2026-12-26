# expressway training lab: code/config layer on the frozen dependency base image.
# Dependencies live in Dockerfile.base, published to GHCR and pinned by digest;
# rebuilding this file never reinstalls packages from upstream.
FROM ghcr.io/10010100111000/expressway-base@sha256:3ca095eb2a2fcd907ff4d45588607a37fac7cefc08a84df0e94bf82080749be5 AS runtime
COPY config/ipsec.conf /etc/ipsec.conf
COPY config/strongswan.conf /etc/strongswan.conf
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
    test -x /usr/lib/ipsec/charon; \
    visudo -cf /etc/sudoers; \
    sshd -t; \
    ipsec --version >/dev/null

EXPOSE 22/tcp 69/udp 500/udp 4500/udp
HEALTHCHECK --interval=15s --timeout=6s --start-period=30s --retries=5 CMD ["/usr/local/bin/expressway-healthcheck"]
ENTRYPOINT ["/usr/local/bin/expressway-entrypoint"]
