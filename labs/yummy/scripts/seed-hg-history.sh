#!/usr/bin/env bash
set -euo pipefail

QA_REPO=/var/www/app-qatesting
DEV_REPO=/home/dev/app-production

install -d -o qa -g qa -m 0770 "$QA_REPO"
cp -a /opt/app/app.py /opt/app/config /opt/app/middleware /opt/app/templates /opt/app/static "$QA_REPO/"
chown -R qa:qa "$QA_REPO"

runuser -u qa -- bash -c '
  set -e
  cd /var/www/app-qatesting
  hg --config format.revlog-compression=zlib init
  cat > .hg/hgrc <<'HGRc'
[storage]
revlog.zlib.level = 0
HGRc
  sed -i "s/\"user\": \"chef\"/\"user\": \"qa\"/; s/3wDo7gSRZIwIHRxZ!/jPAd!XQCtn8Oc@2B/" app.py
  hg add
  HGUSER="dev" hg commit -m "dev: initial application and database configuration" --date "2024-05-28 10:13 -0400"
  sed -i "s/\"user\": \"qa\"/\"user\": \"chef\"/; s/jPAd!XQCtn8Oc@2B/3wDo7gSRZIwIHRxZ!/" app.py
  HGUSER="dev" hg commit -m "dev: updated db creds" --date "2024-05-28 10:25 -0400"
  printf "\n# QA review copy\n" >> README.md
  HGUSER="qa" hg add README.md
  HGUSER="qa" hg commit -m "qa: review copy" --date "2024-05-28 10:32 -0400"
'

chown -R qa:qa "$QA_REPO"
chown www-data:qa "$QA_REPO"
chmod 0770 "$QA_REPO"
find "$QA_REPO" -type d -exec chmod 0750 {} +
find "$QA_REPO" -type f -exec chmod 0640 {} +
chmod 0770 "$QA_REPO/.hg"

cat > /home/qa/.hgrc <<'HGRc'
[ui]
username = qa

[trusted]
users = qa, dev
groups = qa, dev
HGRc
chown qa:qa /home/qa/.hgrc
chmod 0664 /home/qa/.hgrc

cat > /home/dev/.hgrc <<'HGRc'
[ui]
username = dev

[trusted]
users = qa, dev
groups = qa, dev
HGRc
chown dev:dev /home/dev/.hgrc

cat > /var/www/.hgrc <<'HGRc'
[ui]
username = www-data

[trusted]
users = qa, www-data, dev
groups = qa, www-data, dev
HGRc
chown www-data:www-data /var/www/.hgrc
chmod 0644 /var/www/.hgrc
chmod 0664 /home/dev/.hgrc

install -d -o dev -g dev -m 0750 "$DEV_REPO"
runuser -u dev -- bash -c '
  set -e
  cd /home/dev/app-production
  hg init
  printf "Production application snapshot\n" > README.md
  hg add README.md
  HGUSER="dev" hg commit -m "production snapshot" --date "2024-05-28 10:20 -0400"
'
chown -R dev:dev "$DEV_REPO"
