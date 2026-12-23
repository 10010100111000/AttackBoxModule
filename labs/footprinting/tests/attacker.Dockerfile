FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash ca-certificates curl dnsutils smbclient rsync tftp-hpa snmp redis-tools netcat-openbsd openssh-client sshpass ldap-utils mariadb-client postgresql-client inetutils-telnet expect rsh-redone-client finger freeradius-utils hydra tcpdump hashcat ocl-icd-libopencl1 pocl-opencl-icd nmap \
 && rm -rf /var/lib/apt/lists/*
COPY tests/e2e.sh /usr/local/bin/footprinting-e2e
COPY tests/ftp-wordlist.txt /usr/local/share/footprinting-ftp-wordlist.txt
COPY tests/telnet-wordlist.txt /usr/local/share/footprinting-telnet-wordlist.txt
COPY tests/radius-wordlist.txt /usr/local/share/footprinting-radius-wordlist.txt
RUN chmod 0755 /usr/local/bin/footprinting-e2e
ENTRYPOINT ["/usr/local/bin/footprinting-e2e"]
