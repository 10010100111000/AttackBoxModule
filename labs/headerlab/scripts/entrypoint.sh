#!/bin/sh
set -eu

install -d -o headerlab -g headerlab -m 0750 /var/lib/headerlab /var/log/headerlab
install -d -o www-data -g www-data -m 0750 /var/cache/nginx/headerlab
install -d -o root -g root -m 0755 /run/nginx

if [ ! -f /var/lib/headerlab/headerlab.sqlite ]; then
  touch /var/lib/headerlab/headerlab.sqlite
  chown headerlab:headerlab /var/lib/headerlab/headerlab.sqlite
  chmod 0640 /var/lib/headerlab/headerlab.sqlite
fi

cd /opt/headerlab
node seed.js
chown -R headerlab:headerlab /var/lib/headerlab
nginx -t
exec /usr/bin/supervisord -n -c /etc/supervisor/conf.d/headerlab.conf
