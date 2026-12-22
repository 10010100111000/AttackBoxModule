# Rebuild the original vulnerable service versions from checksum-pinned upstream source archives.
FROM debian:bookworm-slim AS samba-build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl libpopt-dev zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL "https://download.samba.org/pub/samba/stable/samba-3.0.20.tar.gz" -o /tmp/samba-3.0.20.tar.gz; \
    echo "e5ecf89ed1be4c2a2f198e9c8b3d60223f2f1172b9d53d5388c08b5377e18e3a  /tmp/samba-3.0.20.tar.gz" | sha256sum -c -; \
    mkdir -p /src/samba; \
    tar -xzf /tmp/samba-3.0.20.tar.gz --strip-components=1 -C /src/samba; \
    rm -f /tmp/samba-3.0.20.tar.gz; \
    cd /src/samba/source; \
    CFLAGS="-O2 -std=gnu89 -fcommon -Wno-error -Wno-implicit-function-declaration -Wno-incompatible-pointer-types" \
    ./configure --prefix=/usr/local/samba --without-ads --without-ldap --without-krb5 --without-winbind --without-pam --without-cups --disable-cups --with-included-popt --without-acl-support --without-quotas; \
    make proto; \
    make -j"$(nproc)" bin/smbd bin/nmbd bin/smbpasswd; \
    mkdir -p /usr/local/samba/sbin /usr/local/samba/bin /usr/local/samba/lib /usr/local/samba/var/locks; \
    cp bin/smbd bin/nmbd /usr/local/samba/sbin/; \
    cp bin/smbpasswd /usr/local/samba/bin/; \
    strip /usr/local/samba/sbin/smbd /usr/local/samba/sbin/nmbd /usr/local/samba/bin/smbpasswd

FROM debian:bookworm-slim AS distcc-build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl libpopt-dev zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL "https://download.samba.org/pub/distcc/distcc-2.18.3.tar.bz2" -o /tmp/distcc-2.18.3.tar.bz2; \
    echo "6500f1bc2a30b1f044ebed79c6ce15457d1712263e65f0db7d6046af262ba434  /tmp/distcc-2.18.3.tar.bz2" | sha256sum -c -; \
    mkdir -p /src/distcc; \
    tar -xjf /tmp/distcc-2.18.3.tar.bz2 --strip-components=1 -C /src/distcc; \
    rm -f /tmp/distcc-2.18.3.tar.bz2; \
    cd /src/distcc; \
    CFLAGS="-O2 -std=gnu89 -fcommon -Wno-error" ./configure --prefix=/usr/local/distcc; \
    make -j"$(nproc)"; \
    make install

FROM debian:bookworm-slim AS nmap-build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    bzip2 build-essential ca-certificates curl file gnupg libpcap-dev \
 && rm -rf /var/lib/apt/lists/*

COPY scripts/nmap-project-signing-key.asc /tmp/nmap-project-signing-key.asc

RUN set -eux; \
    curl -fsSL "https://nmap.org/dist-old/nmap-4.53.tar.bz2" -o /tmp/nmap-4.53.tar.bz2; \
    curl -fsSL "https://nmap.org/dist-old/sigs/nmap-4.53.tar.bz2.gpg.txt" -o /tmp/nmap-4.53.tar.bz2.gpg.txt; \
    gpg --batch --import /tmp/nmap-project-signing-key.asc; \
    fingerprint="$(gpg --batch --with-colons --fingerprint 6B9355D0 | awk -F: '$1 == "fpr" { print $10; exit }')"; \
    test "$fingerprint" = "436D66AB9A798425FDA0E3F801AF9F036B9355D0"; \
    gpg --batch --verify /tmp/nmap-4.53.tar.bz2.gpg.txt /tmp/nmap-4.53.tar.bz2; \
    mkdir -p /src/nmap; \
    tar -xjf /tmp/nmap-4.53.tar.bz2 --strip-components=1 -C /src/nmap; \
    rm -f /tmp/nmap-4.53.tar.bz2 /tmp/nmap-4.53.tar.bz2.gpg.txt; \
    cd /src/nmap; \
    CFLAGS="-O2 -std=gnu89 -fcommon -Wno-error" \
    CXXFLAGS="-O2 -std=gnu++98 -fpermissive -Wno-error -include stddef.h" \
    ./configure --prefix=/usr/local/nmap --without-zenmap --without-openssl; \
    make -j"$(nproc)"; \
    make install

# Intentionally use the clean upstream archive; do not ship the later compromised backdoor tarball.
FROM debian:bookworm-slim AS vsftpd-build

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl libcap-dev libcrypt-dev libpam0g-dev \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL "https://security.appspot.com/downloads/vsftpd-2.3.4.tar.gz" -o /tmp/vsftpd-2.3.4.tar.gz; \
    echo "b466edf96437afa2b2bea6981d4ab8b0204b83ca0a2ac94bef6b62b42cc71a5a  /tmp/vsftpd-2.3.4.tar.gz" | sha256sum -c -; \
    mkdir -p /src/vsftpd; \
    tar -xzf /tmp/vsftpd-2.3.4.tar.gz --strip-components=1 -C /src/vsftpd; \
    rm -f /tmp/vsftpd-2.3.4.tar.gz; \
    cd /src/vsftpd; \
    make -j"$(nproc)" vsftpd LIBS="-lpam -lcap -lcrypt"

FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

# Use a shell that preserves the inherited effective UID for the original SUID Nmap interactive path.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates libcap2 libcrypt1 libpcap0.8 libpopt0 libpam0g libssl3 libstdc++6 openssh-server procps zsh zlib1g \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -u 1000 -d /home/makis -s /bin/bash makis \
 && mkdir -p /run/sshd /var/run/vsftpd/empty /srv/ftp /var/lib/samba/printers /var/log \
 && useradd --system --home-dir /srv/ftp --no-create-home --shell /usr/sbin/nologin ftp \
 && chown root:root /srv/ftp \
 && chmod 0755 /srv/ftp \
 && ln -sf /bin/zsh /bin/sh

COPY --from=samba-build /usr/local/samba /usr/local/samba
COPY --from=distcc-build /usr/local/distcc /usr/local/distcc
COPY --from=nmap-build /usr/local/nmap /usr/local/nmap
COPY --from=vsftpd-build /src/vsftpd/vsftpd /usr/sbin/vsftpd
COPY config/smb.conf /usr/local/samba/lib/smb.conf
COPY config/vsftpd.conf /etc/vsftpd.conf
COPY scripts/mapusers.sh /usr/local/samba/bin/mapusers.sh
COPY scripts/entrypoint.sh /usr/local/bin/lame-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/lame-healthcheck

RUN set -eux; \
    chmod 0644 /usr/local/samba/lib/smb.conf /etc/vsftpd.conf; \
    chmod 0755 /usr/local/samba/bin/mapusers.sh /usr/local/bin/lame-entrypoint /usr/local/bin/lame-healthcheck /srv/ftp; \
    ln -s /usr/local/nmap/bin/nmap /usr/bin/nmap; \
    chown root:root /usr/local/nmap/bin/nmap; \
    chmod 4755 /usr/local/nmap/bin/nmap; \
    printf '%s\\n' 'TTP{lame_user_4d8a1e7c}' > /home/makis/user.txt; \
    chown makis:makis /home/makis/user.txt; \
    chmod 0644 /home/makis/user.txt; \
    printf '%s\\n' 'TTP{lame_root_9f2c6b03}' > /root/root.txt; \
    chown root:root /root/root.txt; \
    chmod 0600 /root/root.txt; \
    echo "lame" > /etc/hostname; \
    sshd -t

EXPOSE 21 22 139 445 3632

HEALTHCHECK --interval=15s --timeout=8s --start-period=15s --retries=3 CMD ["/usr/local/bin/lame-healthcheck"]

ENTRYPOINT ["/usr/local/bin/lame-entrypoint"]
