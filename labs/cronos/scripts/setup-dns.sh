#!/bin/bash
set -euo pipefail
target_ip="$(hostname -I 2>/dev/null | awk '{print $1}' || true)"
# The generic image smoke starts in --network none, without an assigned
# non-loopback address. Keep BIND functional on loopback for health checks.
# Normal sandbox networking always uses the actual assigned container IP.
if [ -z "$target_ip" ]; then target_ip="127.0.0.1"; fi
[[ "$target_ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Unable to detect IPv4"; exit 1; }
IFS=. read -r a b c d <<<"$target_ip"
reverse_zone="$c.$b.$a.in-addr.arpa"
serial="$(date +%Y%m%d%H)"
mkdir -p /etc/bind/zones /var/cache/bind
cat > /etc/bind/zones/db.cronos.test <<EOF
\$TTL 3600
@ IN SOA ns1.cronos.test. admin.cronos.test. ($serial 3600 900 604800 600)
@ IN NS ns1.cronos.test.
@ IN A $target_ip
ns1 IN A $target_ip
www IN A $target_ip
admin IN A $target_ip
_stage IN TXT "$(cat /etc/cronos/dns.flag)"
EOF
cat > /etc/bind/zones/db.cronos.reverse <<EOF
\$TTL 3600
@ IN SOA ns1.cronos.test. admin.cronos.test. ($serial 3600 900 604800 600)
@ IN NS ns1.cronos.test.
$d IN PTR ns1.cronos.test.
EOF
cat > /etc/bind/named.conf <<EOF
options {
  directory "/var/cache/bind";
  recursion no;
  allow-query { any; };
  listen-on port 53 { any; };
  listen-on-v6 { none; };
  dnssec-validation no;
};
zone "cronos.test" {
  type master;
  file "/etc/bind/zones/db.cronos.test";
  allow-transfer { any; };
};
zone "$reverse_zone" {
  type master;
  file "/etc/bind/zones/db.cronos.reverse";
  allow-transfer { any; };
};
EOF
chmod 0644 /etc/bind/zones/db.cronos.test /etc/bind/zones/db.cronos.reverse /etc/bind/named.conf
named-checkconf /etc/bind/named.conf
named-checkzone cronos.test /etc/bind/zones/db.cronos.test
named-checkzone "$reverse_zone" /etc/bind/zones/db.cronos.reverse
