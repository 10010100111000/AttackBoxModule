#!/bin/bash
# NFS service initialization follows the course service plan.
set -euo pipefail
mkdir -p /run/sshd /run/samba /run/vsftpd/empty /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/rsync/releases /srv/rsync/finance /srv/tftp /etc/footprinting /run/mysqld
FTP_FLAG='TTP{footprinting_ftp_4a91c2}'
SSH_FLAG='TTP{footprinting_ssh_5e21a8}'
DNS_FLAG='TTP{footprinting_dns_6f31c9}'
DNS_PRIVATE_FLAG='TTP{footprinting_dns_private_2a84c1}'
SMB_FLAG='TTP{footprinting_smb_7b20d1}'
RSYNC_FLAG='TTP{footprinting_rsync_2c83e5}'
RSYNC_PRIVATE_FLAG='TTP{footprinting_rsync_private_7e42b1}'
TFTP_FLAG='TTP{footprinting_tftp_93f6a1}'
RSH_FLAG='TTP{footprinting_rsh_6c91e4}'
IMAP_PRIVATE_FLAG='TTP{footprinting_imap_private_4c82d1}'
POP3_PRIVATE_FLAG='TTP{footprinting_pop3_private_8b31e5}'
SNMP_FLAG='TTP{footprinting_snmp_3a80d2}'
SNMP_PRIVATE_FLAG='TTP{footprinting_snmp_private_6c12e8}'
printf '%s\n' "$SNMP_PRIVATE_FLAG" > /etc/footprinting/snmp-audit.txt
chmod 0644 /etc/footprinting/snmp-audit.txt
cat > /srv/ftp/public/quarterly-report.txt <<EOF
Northstar FTP release note.
Public archive marker: $FTP_FLAG
EOF
cat > /srv/samba/public/operations-note.txt <<EOF
Northstar SMB operations note.
Public share marker: $SMB_FLAG
EOF
cp /opt/footprinting/ssh-key-candidates/maintenance_ed25519.pub /srv/samba/public/maintenance-key.pub
cat > /srv/samba/public/deployment-note.txt <<'EOF'
Northstar maintenance handover.
SSH account: test
Authorized user key: maintenance-key.pub
The public key identifies the client account. The SSH host key identifies the server; these are different credentials.
Candidate private keys are retained in the public release archive.
EOF
chmod 0644 /srv/samba/public/maintenance-key.pub /srv/samba/public/deployment-note.txt
printf 'Northstar release index.\nPublic audit marker: %s\n' "$RSYNC_FLAG" > /srv/rsync/releases/release-index.txt
printf '%s' 'password' | sha256sum | awk '{print $1}' > /srv/rsync/releases/legacy-sync.sha256
cat > /srv/rsync/releases/deployment-note.txt <<EOF
Northstar legacy deployment sync record.
Restricted module: finance
Service account: finance_ro
Credential fingerprint: legacy-sync.sha256
EOF
printf 'Northstar restricted finance archive.\nQuarterly archive marker: %s\n' "$RSYNC_PRIVATE_FLAG" > /srv/rsync/finance/quarterly-archive.txt
printf 'finance_ro:password\n' > /etc/rsyncd.secrets
chmod 0600 /etc/rsyncd.secrets
chmod 0644 /srv/rsync/releases/* /srv/rsync/finance/*
cat > /srv/tftp/network.cfg <<EOF
# Northstar legacy network configuration
management_vlan=24
dns_server=ns1.northstar.ttp
ntp_server=ntp.northstar.ttp
backup_policy=read-only
audit_marker=$TFTP_FLAG
EOF
printf 'Northstar maintenance account notes.\nSSH service flag: %s\n' "$SSH_FLAG" > /home/test/connection-notes.txt
printf '%s\n' "$DNS_FLAG" > /etc/footprinting/dns.flag
useradd --create-home --shell /bin/bash support
printf 'support:Northstar-Backup-Only-2026\n' | chpasswd
printf '+ +\n' > /home/support/.rhosts
chown support:support /home/support/.rhosts
chmod 0600 /home/support/.rhosts
printf 'Northstar support access note.\nRSH trust marker: %s\n' "$RSH_FLAG" > /home/support/rsh-note.txt
chown support:support /home/support/rsh-note.txt
chmod 0640 /home/support/rsh-note.txt

useradd --create-home --shell /bin/bash guest
useradd --create-home --shell /bin/bash admin
printf 'guest:12345\nadmin:password\n' | chpasswd
for user in guest admin; do
  install -d -o "$user" -g "$user" -m 0700 "/home/$user/Maildir" \
    "/home/$user/Maildir/cur" "/home/$user/Maildir/new" "/home/$user/Maildir/tmp"
done
cat > /home/guest/Maildir/new/1700000000.1.northstar <<EOF
From: noc@northstar.ttp
To: guest@northstar.ttp
Subject: Archived mailbox notice
Date: Tue, 21 Oct 2025 09:00:00 +0000
Message-ID: <guest-archive@northstar.ttp>

The guest mailbox archive marker is TTP{footprinting_imap_7c20b5}.
EOF
install -d -o guest -g guest -m 0700 /home/guest/Maildir/.Archive /home/guest/Maildir/.Archive/cur /home/guest/Maildir/.Archive/new /home/guest/Maildir/.Archive/tmp
cat > /home/guest/Maildir/.Archive/new/1700000001.3.northstar <<EOF
From: security@northstar.ttp
To: guest@northstar.ttp
Subject: Mailbox access review
Date: Tue, 21 Oct 2025 09:10:00 +0000
Message-ID: <guest-audit@northstar.ttp>

The archived mailbox review marker is $IMAP_PRIVATE_FLAG.
EOF
cat > /home/admin/Maildir/new/1700000000.2.northstar <<EOF
From: noc@northstar.ttp
To: admin@northstar.ttp
Subject: Legacy POP mailbox notice
Date: Tue, 21 Oct 2025 09:05:00 +0000
Message-ID: <admin-archive@northstar.ttp>

The POP3 mailbox marker is TTP{footprinting_pop3_9a31e6}.
EOF
cat > /home/admin/Maildir/new/1700000001.3.northstar <<EOF
From: security@northstar.ttp
To: admin@northstar.ttp
Subject: Secondary mailbox audit
Date: Tue, 21 Oct 2025 09:15:00 +0000
Message-ID: <admin-audit@northstar.ttp>

The secondary POP3 archive marker is $POP3_PRIVATE_FLAG.
EOF
chown -R guest:guest /home/guest/Maildir
chown -R admin:admin /home/admin/Maildir
chown -R root:root /srv/ftp
chown -R root:root /srv/samba/public /srv/rsync
chown -R root:root /srv/tftp
chmod 0644 /srv/tftp/network.cfg
chown root:test /home/test /home/test/connection-notes.txt
chmod 0750 /home/test
chmod 0440 /home/test/connection-notes.txt
chmod 0755 /srv/ftp /srv/ftp/public /srv/samba /srv/samba/public /srv/rsync /srv/rsync/releases /srv/tftp
chown bind:bind /etc/footprinting/dns.flag
chmod 0640 /etc/footprinting/dns.flag
cat > /etc/ssh/sshd_config <<'EOF'
Port 22
AddressFamily any
ListenAddress 0.0.0.0
HostKey /etc/ssh/ssh_host_ed25519_key
HostKey /etc/ssh/ssh_host_rsa_key
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
KbdInteractiveAuthentication no
UsePAM yes
AllowUsers test
AllowTcpForwarding local
PermitOpen 127.0.0.1:3306
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
Subsystem sftp internal-sftp
EOF
sshd -t
cat > /etc/vsftpd.conf <<'EOF'
listen=YES
listen_ipv6=NO
anonymous_enable=YES
no_anon_password=YES
anon_root=/srv/ftp
local_enable=NO
ftpd_banner=Northstar FTP Service
write_enable=NO
anon_upload_enable=NO
anon_mkdir_write_enable=NO
anon_other_write_enable=NO
anon_world_readable_only=YES
dirmessage_enable=YES
use_localtime=YES
xferlog_enable=YES
connect_from_port_20=YES
secure_chroot_dir=/run/vsftpd/empty
pam_service_name=vsftpd
EOF
target_ip="$(hostname -I 2>/dev/null | awk '{print $1}' || true)"
[ -n "$target_ip" ] || target_ip=127.0.0.1
serial="$(date +%Y%m%d%H)"
cat > /etc/bind/named.conf <<'EOF'
options {
    directory "/var/cache/bind";
    listen-on { any; };
    listen-on-v6 { none; };
    allow-query { any; };
    recursion no;
    dnssec-validation no;
};
zone "northstar.ttp" {
    type master;
    file "/etc/bind/zones/db.northstar.ttp";
    allow-transfer { any; };
};
EOF
cat > /etc/bind/zones/db.northstar.ttp <<EOF
\$TTL 3600
@ IN SOA ns1.northstar.ttp. hostmaster.northstar.ttp. ($serial 3600 900 604800 300)
@ IN NS ns1.northstar.ttp.
@ IN A $target_ip
ns1 IN A $target_ip
ftp IN A $target_ip
files IN A $target_ip
archive IN A $target_ip
mail IN A $target_ip
backup IN CNAME files.northstar.ttp.
@ IN MX 10 mail.northstar.ttp.
_migration IN TXT "$DNS_PRIVATE_FLAG"
_transfer IN TXT "$DNS_FLAG"
EOF
chown bind:bind /etc/bind/zones/db.northstar.ttp
chmod 0644 /etc/bind/zones/db.northstar.ttp
named-checkconf /etc/bind/named.conf
named-checkzone northstar.ttp /etc/bind/zones/db.northstar.ttp >/dev/null
cat > /etc/samba/smb.conf <<'EOF'
[global]
   workgroup = NORTHSTAR
   netbios name = NORTHSTAR-FS
   server string = Northstar File Services
   server role = standalone server
   server min protocol = SMB2_02
   server max protocol = SMB3_11
   server signing = auto
   map to guest = Bad User
   restrict anonymous = 0
   usershare allow guests = yes
   smb ports = 139 445
   log file = /var/log/samba/log.%m
   max log size = 1000
[public]
   comment = Public operations documents
   path = /srv/samba/public
   browseable = yes
   read only = yes
   guest ok = yes
EOF
testparm -s >/dev/null
cat > /etc/rsyncd.conf <<'EOF'
uid = nobody
gid = nogroup
use chroot = no
max connections = 10
pid file = /run/rsyncd.pid
log file = /var/log/rsyncd.log
[releases]
    comment = Northstar release archive
    path = /srv/rsync/releases
    read only = yes
    list = yes
[finance]
    comment = Northstar restricted finance archive
    path = /srv/rsync/finance
    read only = yes
    list = yes
    auth users = finance_ro
    secrets file = /etc/rsyncd.secrets
EOF
cat > /etc/snmp/snmpd.conf <<'EOF'
agentAddress udp:161
rocommunity public
sysLocation TTP{footprinting_snmp_3a80d2}
sysContact noc@northstar.ttp
sysDescr Northstar network appliance
extend northstarAudit /bin/cat /etc/footprinting/snmp-audit.txt
sysName ns-file-node
EOF
cat > /etc/supervisor/conf.d/footprinting.conf <<'EOF'
[unix_http_server]
file=/run/supervisor.sock
chmod=0700
[supervisord]
nodaemon=true
logfile=/dev/null
pidfile=/run/supervisord.pid
user=root
[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface
[supervisorctl]
serverurl=unix:///run/supervisor.sock
[program:sshd]
command=/usr/sbin/sshd -D -e
autorestart=true
priority=10
[program:bind]
command=/usr/sbin/named -g -u bind -c /etc/bind/named.conf
autorestart=true
priority=20
[program:vsftpd]
command=/usr/sbin/vsftpd /etc/vsftpd.conf
autorestart=true
priority=30
[program:smbd]
command=/usr/sbin/smbd --foreground --no-process-group
autorestart=true
priority=40
[program:rsync]
command=/usr/bin/rsync --daemon --no-detach --config=/etc/rsyncd.conf
autorestart=true
priority=50
[program:tftpd]
command=/usr/sbin/in.tftpd --foreground --listen --address 0.0.0.0:69 --user tftp --secure /srv/tftp
autorestart=true
priority=60
[program:snmpd]
command=/usr/sbin/snmpd -f -Lo
autorestart=true
priority=70
[program:postfix]
command=/usr/sbin/postfix start-fg
autorestart=true
priority=110
[program:dovecot]
command=/usr/sbin/dovecot -F
autorestart=true
priority=120
[program:mariadb]
command=/usr/local/bin/footprinting-start-mariadb
autorestart=true
priority=140
[program:inetd]
command=/usr/sbin/inetd -d
autorestart=true
priority=160
EOF
postfix check
doveconf -n >/dev/null

exec /usr/bin/supervisord -n -c /etc/supervisor/conf.d/footprinting.conf
