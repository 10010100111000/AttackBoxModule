#!/bin/bash
set -euo pipefail
mkdir -p /run/sshd /run/samba /run/vsftpd/empty /run/redis /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/rsync/releases /srv/tftp /srv/webdav /etc/footprinting /var/lib/redis
FTP_FLAG='TTP{footprinting_ftp_4a91c2}'
SSH_FLAG='TTP{footprinting_ssh_5e21a8}'
DNS_FLAG='TTP{footprinting_dns_6f31c9}'
SMB_FLAG='TTP{footprinting_smb_7b20d1}'
RSYNC_FLAG='TTP{footprinting_rsync_2c83e5}'
TFTP_FLAG='TTP{footprinting_tftp_93f6a1}'
SNMP_FLAG='TTP{footprinting_snmp_3a80d2}'
REDIS_FLAG='TTP{footprinting_redis_1c72f0}'
MEMCACHED_FLAG='TTP{footprinting_memcached_5b84e3}'
WEBDAV_FLAG='TTP{footprinting_webdav_8d10b4}'
printf 'Northstar FTP release note.\n' > "/srv/ftp/public/quarterly-report_${FTP_FLAG}.txt"
printf 'Northstar SMB operations note.\n' > "/srv/samba/public/operations-note_${SMB_FLAG}.txt"
printf 'Northstar rsync release archive.\n' > "/srv/rsync/releases/release-index_${RSYNC_FLAG}.txt"
printf '# Northstar legacy network configuration\nmanagement_vlan=24\naudit_marker=%s\n' "$TFTP_FLAG" > /srv/tftp/network.cfg
printf 'Northstar WebDAV maintenance document.\n' > "/srv/webdav/maintenance_${WEBDAV_FLAG}.txt"
printf 'Northstar maintenance account notes.\nSSH service flag: %s\n' "$SSH_FLAG" > /home/test/connection-notes.txt
printf '%s\n' "$DNS_FLAG" > /etc/footprinting/dns.flag
printf '%s\n' "$SNMP_FLAG" > /etc/footprinting/snmp.flag
printf '%s\n' "$REDIS_FLAG" > /etc/footprinting/redis.flag
printf '%s\n' "$MEMCACHED_FLAG" > /etc/footprinting/memcached.flag
chown -R ftp:ftp /srv/ftp
chown -R root:root /srv/samba /srv/rsync /srv/tftp /srv/webdav
chown test:test /home/test/connection-notes.txt
chmod 0640 /home/test/connection-notes.txt
chmod 0755 /srv/ftp /srv/ftp/public /srv/samba /srv/samba/public /srv/rsync /srv/rsync/releases /srv/tftp /srv/webdav
chmod 0644 /etc/footprinting/*.flag
chown Debian-snmp:Debian-snmp /etc/footprinting/snmp.flag
chown redis:redis /etc/footprinting/redis.flag
chown bind:bind /etc/footprinting/dns.flag
chown memcache:memcache /etc/footprinting/memcached.flag
chmod 0640 /etc/footprinting/redis.flag /etc/footprinting/snmp.flag /etc/footprinting/dns.flag /etc/footprinting/memcached.flag
cat > /etc/ssh/sshd_config <<'EOF'
Port 22
AddressFamily any
ListenAddress 0.0.0.0
HostKey /etc/ssh/ssh_host_ed25519_key
HostKey /etc/ssh/ssh_host_rsa_key
PermitRootLogin no
PasswordAuthentication yes
KbdInteractiveAuthentication no
UsePAM yes
AllowUsers test
Subsystem sftp internal-sftp
EOF
cat > /etc/vsftpd.conf <<'EOF'
listen=YES
listen_ipv6=NO
anonymous_enable=YES
no_anon_password=YES
anon_root=/srv/ftp
local_enable=NO
write_enable=NO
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
webdav IN A $target_ip
_transfer IN TXT "$DNS_FLAG"
EOF
chown bind:bind /etc/bind/zones/db.northstar.ttp
chmod 0644 /etc/bind/zones/db.northstar.ttp
named-checkconf /etc/bind/named.conf
named-checkzone northstar.ttp /etc/bind/zones/db.northstar.ttp >/dev/null
cat > /etc/samba/smb.conf <<'EOF'
[global]
   workgroup = NORTHSTAR
   server string = Northstar File Services
   server role = standalone server
   map to guest = Bad User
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
EOF
cat > /etc/snmp/snmpd.conf <<'EOF'
agentAddress udp:161
agentuser Debian-snmp
agentgroup Debian-snmp
rocommunity public default
sysLocation Northstar Operations
sysContact noc@northstar.ttp
sysName ns-file-node
extend footprintingFlag /usr/local/bin/footprinting-snmp-flag
EOF
cat > /etc/redis/redis.conf <<'EOF'
bind 0.0.0.0
protected-mode no
port 6379
daemonize no
supervised no
pidfile /run/redis/redis-server.pid
logfile ""
dir /var/lib/redis
dbfilename dump.rdb
appendonly no
save ""
EOF
chown -R redis:redis /var/lib/redis /run/redis
cat > /etc/apache2/sites-available/000-default.conf <<'EOF'
<VirtualHost *:80>
    ServerName webdav.northstar.ttp
    DocumentRoot /srv/webdav
    <Directory /srv/webdav>
        Options Indexes
        AllowOverride None
        Dav On
        Require all granted
    </Directory>
    ErrorLog ${APACHE_LOG_DIR}/error.log
    CustomLog ${APACHE_LOG_DIR}/access.log combined
</VirtualHost>
EOF
a2enmod dav dav_fs >/dev/null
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
command=/usr/sbin/in.tftpd --foreground --listen --address 0.0.0.0:69 --secure /srv/tftp
autorestart=true
priority=60
[program:snmpd]
command=/usr/sbin/snmpd -f -Lo -c /etc/snmp/snmpd.conf
autorestart=true
priority=70
[program:redis]
command=/usr/local/bin/footprinting-start-redis
autorestart=true
priority=80
[program:memcached]
command=/usr/local/bin/footprinting-start-memcached
autorestart=true
priority=90
[program:apache]
command=/usr/sbin/apache2ctl -D FOREGROUND
autorestart=true
priority=100
EOF
exec /usr/bin/supervisord -n -c /etc/supervisor/conf.d/footprinting.conf
