FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash ca-certificates netbase curl dnsutils util-linux nfs-common smbclient samba-common-bin rsync tftp-hpa snmp netcat-openbsd openssh-client sshpass mariadb-client ipmitool python3-venv perl rsh-redone-client hydra hashcat ocl-icd-libopencl1 pocl-opencl-icd nmap \
 && mkdir -p /tmp/zipmi-src \
 && curl -fsSL https://github.com/zenfish/zipmi/archive/c80a18f0e4f57b4a57bcf9374b699c10533271c4.tar.gz | tar -xz --strip-components=1 -C /tmp/zipmi-src \
 && python3 -m venv /opt/zipmi-venv \
 && /opt/zipmi-venv/bin/pip install --no-cache-dir /tmp/zipmi-src \
 && rm -rf /tmp/zipmi-src /var/lib/apt/lists/*
COPY tests/e2e.sh /usr/local/bin/footprinting-e2e
COPY tests/smtp-user-enum.pl /usr/local/bin/smtp-user-enum.pl
COPY tests/smtp-wordlist.txt /usr/local/share/footprinting-wordlist.txt
COPY tests/ftp-wordlist.txt /usr/local/share/footprinting-ftp-wordlist.txt
COPY tests/ipmi-wordlist.txt /usr/local/share/footprinting-ipmi-wordlist.txt
ENV PATH="/opt/zipmi-venv/bin:${PATH}"
RUN chmod 0755 /usr/local/bin/footprinting-e2e /usr/local/bin/smtp-user-enum.pl
ENTRYPOINT ["/usr/local/bin/footprinting-e2e"]
