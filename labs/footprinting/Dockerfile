FROM debian:bookworm-slim AS unfs3-build
RUN apt-get update \
 && apt-get install -y --no-install-recommends autoconf automake bison ca-certificates curl flex gcc libc6-dev libtirpc-dev make pkg-config \
 && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /src/unfs3 /stage \
 && curl -fsSL https://github.com/unfs3/unfs3/archive/refs/tags/unfs3-0.11.0.tar.gz | tar -xz --strip-components=1 -C /src/unfs3 \
 && cd /src/unfs3 \
 && ./bootstrap \
 && ./configure --prefix=/usr \
 && make -j2 \
 && make install DESTDIR=/stage

FROM debian:bookworm-slim AS openipmi-build
ENV DEBIAN_FRONTEND=noninteractive
RUN printf '%s\n' 'deb-src http://deb.debian.org/debian bookworm main' > /etc/apt/sources.list.d/debian-src.list \
 && apt-get update \
 && apt-get build-dep -y --no-install-recommends openipmi \
 && apt-get install -y --no-install-recommends patch \
 && mkdir -p /src \
 && cd /src \
 && apt-get source openipmi \
 && rm -rf /var/lib/apt/lists/*
COPY patches/openipmi-sessionless-rmcpp.patch /tmp/openipmi-sessionless-rmcpp.patch
RUN set -eu; \
    src="$(find /src -mindepth 1 -maxdepth 1 -type d -name 'openipmi-*' -print -quit)"; \
    test -n "$src"; \
    cd "$src"; \
    patch -p1 < /tmp/openipmi-sessionless-rmcpp.patch; \
    DEB_BUILD_OPTIONS=nocheck dpkg-buildpackage -b -uc -us -d; \
    mkdir -p /stage; \
    for package in /src/*.deb; do \
      if dpkg-deb -c "$package" | grep -Eq 'usr/bin/ipmi_sim|libIPMIlanserv\.so'; then \
        dpkg-deb -x "$package" /stage; \
      fi; \
    done; \
    test -x /stage/usr/bin/ipmi_sim; \
    find /stage/usr/lib -name 'libIPMIlanserv.so*' -print -quit | grep -q .

FROM debian:bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends debconf-utils \
 && printf '%s\n' \
    'postfix postfix/mailname string northstar.ttp' \
    'postfix postfix/main_mailer_type select Internet Site' | debconf-set-selections \
 && apt-get install -y --no-install-recommends bind9 bind9-utils openssh-server vsftpd samba rsync tftpd-hpa snmpd supervisor procps bash ca-certificates postfix dovecot-imapd dovecot-pop3d mariadb-server openbsd-inetd rsh-server rpcbind nfs-common openipmi ipmitool python3 \
 && test -x /usr/sbin/in.rexecd \
 && test -x /usr/sbin/in.rlogind \
 && test -x /usr/sbin/in.rshd \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --shell /bin/bash test \
 && echo 'test:123456' | chpasswd \
 && mkdir -p /run/sshd /run/samba /run/vsftpd/empty /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/rsync/releases /srv/tftp /etc/footprinting /etc/footprinting/ipmi /etc/footprinting/flags /run/ipmi /var/lib/footprinting/ipmi-state /run/mysqld \
 && chown -R bind:bind /var/cache/bind /etc/bind/zones \
 && ssh-keygen -A \
 && install -d -o test -g test -m 0700 /home/test/.ssh \
 && install -d -m 0700 /opt/footprinting/ssh-key-candidates \
 && ssh-keygen -q -t ed25519 -N '' -C 'northstar-maintenance' -f /opt/footprinting/ssh-key-candidates/maintenance_ed25519 \
 && ssh-keygen -q -t ed25519 -N '' -C 'northstar-legacy-backup' -f /opt/footprinting/ssh-key-candidates/legacy_backup_ed25519 \
 && install -o test -g test -m 0600 /opt/footprinting/ssh-key-candidates/maintenance_ed25519.pub /home/test/.ssh/authorized_keys \
 && tar -cf /srv/rsync/releases/ssh-key-candidates.tar -C /opt/footprinting/ssh-key-candidates maintenance_ed25519 legacy_backup_ed25519 \
 && chmod 0644 /srv/rsync/releases/ssh-key-candidates.tar.gz \
 && rm -f /usr/bin/ssh /usr/bin/scp /usr/bin/sftp /usr/bin/ssh-keygen /usr/bin/ssh-agent /usr/bin/ssh-add /usr/bin/openssl /usr/bin/smbclient /usr/bin/dig /usr/bin/nslookup /usr/bin/host /usr/bin/snmpwalk /usr/bin/snmpget /usr/bin/tftp /usr/bin/mariadb /usr/bin/mysql /usr/bin/mysqladmin /usr/bin/mariadb-admin /usr/bin/mariadb-dump /usr/bin/mysqldump /usr/bin/mysqlcheck /usr/bin/mariadb-check /usr/bin/rsh /usr/bin/rlogin /usr/bin/rcp /usr/bin/rexec /usr/bin/rsh-redone-rsh /usr/bin/rsh-redone-rlogin \
 && for tool in nmap hydra john hashcat smbclient snmpwalk snmpget dig nslookup host tftp ssh ftp curl nc openssl mariadb mysql mysqladmin mariadb-admin mysqldump rsh rlogin rcp rexec rsh-redone-rsh rsh-redone-rlogin; do ! command -v "$tool" >/dev/null 2>&1; done

COPY --from=unfs3-build /stage/usr/sbin/unfsd /usr/sbin/unfsd
COPY --from=openipmi-build /stage/usr/bin/ipmi_sim /usr/bin/ipmi_sim
COPY --from=openipmi-build /stage/usr/lib/ /usr/lib/
RUN ldconfig && ! ldd /usr/bin/ipmi_sim | grep -q 'not found'
COPY config/exports /etc/exports
RUN mkdir -p /srv/nfs/public /srv/nfs/legacy \
 && printf '%s\n' 'Northstar NFS public export. Read-only and root-squashed.' > /srv/nfs/public/readme.txt \
 && printf '%s\n' 'Northstar legacy NFS export.' 'Restricted operations marker: TTP{footprinting_nfs_2e71c4}' > /srv/nfs/legacy/root-only.txt \
 && chown -R root:root /srv/nfs \
 && chmod 0755 /srv/nfs /srv/nfs/public /srv/nfs/legacy \
 && chmod 0644 /srv/nfs/public/readme.txt \
 && chmod 0600 /srv/nfs/legacy/root-only.txt \
 && unfsd -T -e /etc/exports
COPY config/postfix-main.cf /etc/postfix/main.cf
COPY config/dovecot.conf /etc/dovecot/dovecot.conf
COPY config/inetd.conf /etc/inetd.conf
COPY config/ipmi-lan.conf /etc/footprinting/ipmi/lan.conf
COPY config/ipmi-system.emu /etc/footprinting/ipmi/system.emu
COPY flags/releases/1.9.0.json /etc/footprinting/flags/1.9.0.json
COPY config/mariadb.cnf /etc/mysql/mariadb.conf.d/50-server.cnf
COPY config/mariadb-init.sql /opt/footprinting/mariadb-init.sql
COPY scripts/start-mariadb.sh /usr/local/bin/footprinting-start-mariadb
COPY scripts/start-nfs-and-footprinting.sh /usr/local/bin/start-nfs-and-footprinting
COPY scripts/start-all-footprinting.sh /usr/local/bin/start-all-footprinting
COPY scripts/start-ipmi.sh /usr/local/bin/footprinting-start-ipmi
COPY scripts/build-ipmi-fru.py /usr/local/bin/footprinting-build-ipmi-fru
COPY scripts/entrypoint.sh /usr/local/bin/footprinting-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/footprinting-healthcheck
RUN chmod 0755 /usr/local/bin/start-nfs-and-footprinting /usr/local/bin/start-all-footprinting /usr/local/bin/footprinting-start-ipmi /usr/local/bin/footprinting-build-ipmi-fru \
 && chmod 0700 /usr/local/bin/footprinting-start-mariadb /usr/local/bin/footprinting-entrypoint /usr/local/bin/footprinting-healthcheck
EXPOSE 111 111/udp 2049 2049/udp 21 22 25 53/tcp 53/udp 69/udp 110 139 143 445 512 513 514 623/udp 873 161/udp
HEALTHCHECK --interval=20s --timeout=15s --start-period=35s --retries=3 CMD ["/usr/local/bin/footprinting-healthcheck"]
ENTRYPOINT ["/usr/local/bin/start-all-footprinting"]
