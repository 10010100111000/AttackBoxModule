#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"

docker exec "$container" bash -lc '
  root_password="$(cat /var/lib/mysql/.usage-root-password)"
  mysql --protocol=socket --socket=/var/lib/mysql/mysql.sock -uroot -p"$root_password" -Nse "
    SELECT IF((SELECT COUNT(*) FROM usage_blog.admin_users WHERE username='''admin''')=1,1,0),
           IF((SELECT COUNT(*) FROM usage_blog.users WHERE email='''member@usage.trytopwn.test''')=1,1,0),
           IF((SELECT COUNT(*) FROM usage_blog.blog_posts)=4,1,0),
           IF((SELECT COUNT(*) FROM usage_blog.admin_users WHERE username='''admin''' AND remember_token IS NOT NULL AND remember_token<> '''''')=1,1,0)
  " | grep -qx "1[[:space:]]1[[:space:]]1[[:space:]]1"
'
echo "PASS: Usage MySQL administrator, community member, four articles and database checkpoint are initialized."
