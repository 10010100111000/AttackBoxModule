FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash ca-certificates curl dnsutils nfs-common smbclient samba-common-bin rsync tftp-hpa snmp redis-tools netcat-openbsd openssh-client sshpass ldap-utils mariadb-client postgresql-client inetutils-telnet expect perl rsh-redone-client finger hydra hashcat ocl-icd-libopencl1 pocl-opencl-icd nmap \
 && rm -rf /var/lib/apt/lists/*
COPY tests/e2e.sh /usr/local/bin/footprinting-e2e
COPY tests/smtp-user-enum.pl /usr/local/bin/smtp-user-enum.pl
COPY challenges/footprinting-smtp/footprinting-wordlist.txt /usr/local/share/footprinting-wordlist.txt
COPY tests/ftp-wordlist.txt /usr/local/share/footprinting-ftp-wordlist.txt
RUN chmod 0755 /usr/local/bin/footprinting-e2e /usr/local/bin/smtp-user-enum.pl
ENTRYPOINT ["/usr/local/bin/footprinting-e2e"]
