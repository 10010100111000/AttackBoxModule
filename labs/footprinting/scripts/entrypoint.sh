#!/bin/bash
set -euo pipefail
mkdir -p /run/sshd /run/samba /run/vsftpd/empty /run/redis /var/cache/bind /etc/bind/zones /srv/ftp/public /srv/samba/public /srv/samba/finance /srv/rsync/releases /srv/rsync/finance /srv/tftp /srv/webdav/private /etc/footprinting /var/lib/redis /var/lib/dav /var/lib/ldap /run/slapd /run/mysqld /var/lib/postgresql/15/main /run/freeradius /run/ircd
FTP_FLAG='TTP{footprinting_ftp_4a91c2}'
FTP_PRIVATE_FLAG='TTP{footprinting_ftp_private_9f2c1a}'
SSH_FLAG='TTP{footprinting_ssh_5e21a8}'
DNS_FLAG='TTP{footprinting_dns_6f31c9}'
DNS_PRIVATE_FLAG='TTP{footprinting_dns_private_2a84c1}'
SMB_FLAG='TTP{footprinting_smb_7b20d1}'
SMB_PRIVATE_FLAG='TTP{footprinting_smb_private_3c7a91}'
RSYNC_FLAG='TTP{footprinting_rsync_2c83e5}'
RSYNC_PRIVATE_FLAG='TTP{footprinting_rsync_private_7e42b1}'
TFTP_FLAG='TTP{footprinting_tftp_93f6a1}'
REDIS_FLAG='TTP{footprinting_redis_1c72f0}'
MEMCACHED_FLAG='TTP{footprinting_memcached_5b84e3}'
REDIS_PRIVATE_FLAG='TTP{footprinting_redis_private_3d91c7}'
MEMCACHED_PRIVATE_FLAG='TTP{footprinting_memcached_private_2e73b9}'
WEBDAV_FLAG='TTP{footprinting_webdav_8d10b4}'
WEBDAV_PRIVATE_FLAG='TTP{footprinting_webdav_private_5c72a1}'
RSH_FLAG='TTP{footprinting_rsh_6c91e4}'
FINGER_FLAG='TTP{footprinting_finger_3d91a7}'
SMTP_FLAG='TTP{footprinting_smtp_4d81a7}'
IMAP_PRIVATE_FLAG='TTP{footprinting_imap_private_4c82d1}'
POP3_PRIVATE_FLAG='TTP{footprinting_pop3_private_8b31e5}'
SNMP_FLAG='TTP{footprinting_snmp_3a80d2}'
SNMP_PRIVATE_FLAG='TTP{footprinting_snmp_private_6c12e8}'
printf '%s\n' "$SNMP_PRIVATE_FLAG" > /etc/footprinting/snmp-audit.txt
chmod 0644 /etc/footprinting/snmp-audit.txt
printf 'Northstar FTP release note.\n' > "/srv/ftp/public/quarterly-report_${FTP_FLAG}.txt"
printf '%s\n' '8846f7eaee8fb117ad06bdd830b7586c' > /srv/ftp/public/legacy-admin.ntlm
chmod 0644 /srv/ftp/public/legacy-admin.ntlm
printf 'Northstar SMB operations note.\n' > "/srv/samba/public/operations-note_${SMB_FLAG}.txt"
printf 'Northstar finance archive.\nQuarterly review marker: %s\n' "$SMB_PRIVATE_FLAG" > /srv/samba/finance/quarterly-review.txt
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
cat > "/srv/webdav/maintenance archive.txt" <<EOF
Northstar WebDAV public maintenance record.
Public collection review marker: $WEBDAV_FLAG
EOF
cat > /srv/webdav/client-profile.txt <<'EOF'
Northstar legacy WebDAV desktop profile
collection=/private/
username=backup
password=password
EOF
cat > "/srv/webdav/private/quarterly archive.txt" <<EOF
Northstar restricted quarterly archive.
Private collection review marker: $WEBDAV_PRIVATE_FLAG
EOF
htpasswd -bcB /etc/apache2/webdav.htpasswd backup 'password' >/dev/null
chown root:www-data /etc/apache2/webdav.htpasswd
chmod 0640 /etc/apache2/webdav.htpasswd
printf 'Northstar maintenance account notes.\nSSH service flag: %s\n' "$SSH_FLAG" > /home/test/connection-notes.txt
printf '%s\n' "$DNS_FLAG" > /etc/footprinting/dns.flag
printf '%s\n' "$REDIS_FLAG" > /etc/footprinting/redis.flag
printf '%s\n' "$MEMCACHED_FLAG" > /etc/footprinting/memcached.flag
printf '%s\n' "$MEMCACHED_PRIVATE_FLAG" > /etc/footprinting/memcached-private.flag
REDIS_ARCHIVE_PASSWORD='password'
printf '%s\n' "$REDIS_PRIVATE_FLAG" > /etc/footprinting/redis-private.flag
printf '%s' "$REDIS_ARCHIVE_PASSWORD" | sha256sum | awk '{print $1}' > /etc/footprinting/redis-archive.sha256
chmod 0644 /etc/footprinting/redis-private.flag /etc/footprinting/redis-archive.sha256

useradd --no-create-home --gid nogroup --shell /usr/sbin/nologin --comment 'Northstar Monitoring Operator' operator

useradd --create-home --shell /bin/bash pi
printf 'pi:1234567\n' | chpasswd
printf 'Northstar legacy remote access note.\nTelnet service flag: TTP{footprinting_telnet_4f82b9}\n' > /home/pi/telnet-note.txt
chown pi:pi /home/pi/telnet-note.txt
chmod 0640 /home/pi/telnet-note.txt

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
useradd --system --no-create-home --user-group --shell /usr/sbin/nologin filesvc
printf 'filesvc:pass%s\n' 'word' | chpasswd
install -d -o root -g root -m 0755 /home/admin/ftp/private
printf 'Northstar authenticated archive.\nAccess review marker: %s\n' "$FTP_PRIVATE_FLAG" > /home/admin/ftp/private/quarterly-archive.txt
chown -R root:root /home/admin/ftp
chmod 0755 /home/admin/ftp /home/admin/ftp/private
chmod 0644 /home/admin/ftp/private/quarterly-archive.txt
printf 'anonymous\nftp\nadmin\n' > /etc/vsftpd.user_list
chmod 0644 /etc/vsftpd.user_list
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
chown -R root:root /srv/samba/public /srv/rsync /srv/webdav
chown -R root:filesvc /srv/samba/finance
chmod 0750 /srv/samba/finance
chmod 0640 /srv/samba/finance/quarterly-review.txt
chown -R www-data:www-data /var/lib/dav
chown -R root:root /srv/tftp
chmod 0644 /srv/tftp/network.cfg
chown test:test /home/test/connection-notes.txt
chmod 0640 /home/test/connection-notes.txt
chmod 0755 /srv/ftp /srv/ftp/public /srv/samba /srv/samba/public /srv/rsync /srv/rsync/releases /srv/tftp /srv/webdav /srv/webdav/private
chmod 0644 /srv/webdav/*.txt /srv/webdav/private/*.txt
chmod 0644 /etc/footprinting/*.flag
chown redis:redis /etc/footprinting/redis.flag
chown bind:bind /etc/footprinting/dns.flag
chown memcache:memcache /etc/footprinting/memcached.flag
chmod 0640 /etc/footprinting/redis.flag /etc/footprinting/dns.flag /etc/footprinting/memcached.flag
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
local_enable=YES
local_root=/home/admin/ftp
chroot_local_user=YES
userlist_enable=YES
userlist_deny=NO
userlist_file=/etc/vsftpd.user_list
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
mail IN A $target_ip
portal IN CNAME webdav.northstar.ttp.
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
[finance]
   comment = Restricted finance archive
   path = /srv/samba/finance
   browseable = yes
   read only = yes
   guest ok = no
   valid users = filesvc
EOF
printf 'pass%s\npass%s\n' 'word' 'word' | smbpasswd -a -s filesvc
pdbedit -L -w filesvc | awk -F: '{print $4}' > /srv/samba/public/filesvc.ntlm
test -s /srv/samba/public/filesvc.ntlm
chmod 0644 /srv/samba/public/filesvc.ntlm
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
user default off
user bootstrap on >bootstrap-secret ~* +@all
user audit on >auditpass ~public:* +ping +info +scan +type +get +hget +hgetall +lrange
user archive on >password ~archive:* +ping +info +scan +type +get +hget +hgetall +lrange
EOF
chown -R redis:redis /var/lib/redis /run/redis
cat > /etc/apache2/sites-available/000-default.conf <<'EOF'
<VirtualHost *:80>
    ServerName webdav.northstar.ttp
    DocumentRoot /srv/webdav
    DavLockDB /var/lib/dav/lockdb
    <Directory "/srv/webdav">
        Options -Indexes
        AllowOverride None
        Dav On
        Require all granted
        <LimitExcept GET HEAD OPTIONS PROPFIND>
            Require all denied
        </LimitExcept>
    </Directory>
    <Directory "/srv/webdav/private">
        AuthType Basic
        AuthName "Northstar WebDAV Archive"
        AuthBasicProvider file
        AuthUserFile /etc/apache2/webdav.htpasswd
        Require valid-user
        <LimitExcept GET HEAD OPTIONS PROPFIND>
            Require all denied
        </LimitExcept>
    </Directory>
    ErrorLog ${APACHE_LOG_DIR}/error.log
    CustomLog ${APACHE_LOG_DIR}/access.log combined
</VirtualHost>
EOF
a2enmod dav dav_fs auth_basic authn_file authz_user >/dev/null
apache2ctl configtest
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
[program:postfix]
command=/usr/sbin/postfix start-fg
autorestart=true
priority=110
[program:dovecot]
command=/usr/sbin/dovecot -F
autorestart=true
priority=120
[program:slapd]
command=/usr/sbin/slapd -f /etc/ldap/slapd.conf -h ldap://0.0.0.0:389 -d 0
user=openldap
autorestart=true
priority=130
[program:mariadb]
command=/usr/local/bin/footprinting-start-mariadb
autorestart=true
priority=140
[program:postgresql]
command=/usr/local/bin/footprinting-start-postgres
user=postgres
autorestart=true
priority=150
[program:inetd]
command=/usr/sbin/inetd -d
autorestart=true
priority=160
[program:freeradius]
command=/usr/sbin/freeradius -f
autorestart=true
priority=170
[program:irc]
command=/usr/local/bin/footprinting-start-irc
autorestart=true
priority=180
EOF
chown nobody:nogroup /run/ircd
chown openldap:openldap /run/slapd /var/lib/ldap
LDAP_PASS="$(printf 'pass%s' 'word')"
LDAP_HASH="$(slappasswd -s "$LDAP_PASS" -h '{SSHA}')"
sed "s|__LDAP_HASH__|$LDAP_HASH|g" /opt/footprinting/ldap-seed.ldif > /run/ldap-seed.ldif
slapadd -f /etc/ldap/slapd.conf -l /run/ldap-seed.ldif
chown -R openldap:openldap /var/lib/ldap
cat > /etc/postfix/recipient_access <<EOF
audit@northstar.ttp REJECT 550 5.1.1 $SMTP_FLAG
EOF
postmap /etc/postfix/recipient_access
postfix check
doveconf -n >/dev/null
/usr/local/bin/footprinting-seed-postgres

exec /usr/bin/supervisord -n -c /etc/supervisor/conf.d/footprinting.conf
