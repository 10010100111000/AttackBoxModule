#!/usr/bin/env bash
set -euo pipefail
umask 077

BASE=http://127.0.0.1:2368
COOKIE=/tmp/linkvortex-seed-cookie.txt
TMP=/tmp/linkvortex-seed
mkdir -p "$TMP"
trap 'rm -f "$COOKIE" "$TMP"/*.json "$TMP"/*.body' EXIT

for attempt in $(seq 1 90); do
  code="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 3 "$BASE/ghost/api/v3/admin/authentication/setup/" -H 'Host: linkvortex.ttp' || true)"
  if [ "$code" = "200" ]; then break; fi
  sleep 2
done
if [ "${code:-}" != "200" ]; then
  echo "Ghost Admin API did not become ready for initial seed." >&2
  exit 1
fi

users="$(mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -Nse "SELECT COUNT(*) FROM ghost.users WHERE email='admin@linkvortex.ttp'" 2>/dev/null || echo 0)"
if [ "$users" = "0" ]; then
  cat > "$TMP/setup.json" <<'JSON'
{"setup":[{"name":"admin","email":"admin@linkvortex.ttp","password":"__OWNER_PASSWORD__","blogTitle":"BitByBit Hardware"}]}
JSON
  python3 - "$TMP/setup.json" <<'PY'
import json,sys
from pathlib import Path
p=sys.argv[1]
data=json.load(open(p))
data["setup"][0]["password"]=Path("/opt/linkvortex/admin-password").read_text().strip()
json.dump(data,open(p,"w"))
PY
  setup_code="$(curl -sS -o "$TMP/setup.body" -w '%{http_code}' \
    -X POST "$BASE/ghost/api/v3/admin/authentication/setup/" \
    -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' \
    -H 'Origin: http://linkvortex.ttp' \
    -H 'Content-Type: application/json' \
    --data-binary @"$TMP/setup.json")"
  if [ "$setup_code" != "201" ]; then
    echo "Ghost owner setup returned HTTP $setup_code:" >&2
    cat "$TMP/setup.body" >&2
    exit 1
  fi
fi

cat > "$TMP/login.json" <<'JSON'
{"grant_type":"password","username":"admin@linkvortex.ttp","password":"__OWNER_PASSWORD__"}
JSON
python3 - "$TMP/login.json" <<'PY'
import json,sys
from pathlib import Path
p=sys.argv[1]
data=json.load(open(p))
data["password"]=Path("/opt/linkvortex/admin-password").read_text().strip()
json.dump(data,open(p,"w"))
PY
login_code="$(curl -sS -o "$TMP/login.body" -w '%{http_code}' \
  -X POST "$BASE/ghost/api/v3/admin/session/" \
  -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' \
  -H 'Origin: http://linkvortex.ttp' \
  -H 'Content-Type: application/json' \
  -c "$COOKIE" \
  --data-binary @"$TMP/login.json")"
if [ "$login_code" != "200" ] && [ "$login_code" != "201" ]; then
  echo "Ghost Admin session creation returned HTTP $login_code:" >&2
  cat "$TMP/login.body" >&2
  exit 1
fi

seed_post_status="$(curl -sS -o /dev/null -w '%{http_code}' "$BASE/ghost/api/v3/admin/posts/slug/building-a-quiet-home-server/" \
  -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' -b "$COOKIE")"
if [ "$seed_post_status" != "200" ]; then
  curl -fsS "$BASE/ghost/api/v3/admin/posts/?limit=all&fields=id,slug" \
    -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' -b "$COOKIE" \
    > "$TMP/existing-posts.json"
  python3 - "$TMP/existing-posts.json" "$TMP/default-post-ids.txt" <<'PY'
import json,sys
posts=json.load(open(sys.argv[1])).get("posts", [])
with open(sys.argv[2], "w") as output:
    for post in posts:
        if post.get("slug") in {"coming-soon", "about"}:
            output.write(post["id"] + "\n")
PY
  while IFS= read -r post_id; do
    [ -n "$post_id" ] || continue
    curl -fsS -X DELETE "$BASE/ghost/api/v3/admin/posts/$post_id/" \
      -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' -b "$COOKIE" >/dev/null
  done < "$TMP/default-post-ids.txt"
  cat > "$TMP/posts.json" <<'JSON'
{
  "posts": [
    {"title":"Building a Quiet Home Server","html":"<p>A practical look at choosing a compact platform for a small home server, balancing power draw, storage expansion and cooling.</p><p>For always-on hardware, reliability and airflow matter more than headline specifications.</p>","status":"published","published_at":"2024-10-12T09:00:00.000Z"},
    {"title":"Understanding Memory for Everyday Workloads","html":"<p>Memory capacity, channel layout and workload shape all affect the experience of a workstation or small server.</p><p>Start with the applications you actually run, then choose a configuration that leaves room for growth.</p>","status":"published","published_at":"2024-09-18T09:00:00.000Z"},
    {"title":"A Practical Guide to Network Storage","html":"<p>Network storage is a combination of disks, filesystems, network throughput and backup discipline.</p><p>A storage appliance is only as useful as the recovery plan behind it.</p>","status":"published","published_at":"2024-08-22T09:00:00.000Z"},
    {"title":"Keeping Desktop Hardware Cool","html":"<p>Good cooling begins with a sensible case layout and a clear path for intake and exhaust air.</p><p>Fan curves, dust filters and cable management all contribute to stable operation.</p>","status":"published","published_at":"2024-07-30T09:00:00.000Z"}
  ]
}
JSON
  python3 - "$TMP/posts.json" "$TMP" <<'PY'
import json,sys
posts=json.load(open(sys.argv[1]))["posts"]
for index, post in enumerate(posts):
    with open(f"{sys.argv[2]}/post-{index}.json", "w") as output:
        json.dump({"posts": [post]}, output)
PY
  for post_file in "$TMP"/post-*.json; do
    posts_code="$(curl -sS -o "$TMP/posts.body" -w '%{http_code}' -X POST "$BASE/ghost/api/v3/admin/posts/?source=html" \
      -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' \
      -H 'Content-Type: application/json' -b "$COOKIE" \
      --data-binary @"$post_file")"
    if [ "$posts_code" != "201" ]; then
      echo "Ghost post seed returned HTTP $posts_code for $post_file:" >&2
      cat "$TMP/posts.body" >&2
      exit 1
    fi
  done
fi

page_status="$(curl -sS -o /dev/null -w '%{http_code}' "$BASE/ghost/api/v3/admin/pages/slug/about-bitbybit-hardware/" \
  -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' -b "$COOKIE")"
if [ "$page_status" != "200" ]; then
  cat > "$TMP/pages.json" <<'JSON'
{"pages":[{"title":"About BitByBit Hardware","html":"<p>BitByBit Hardware covers practical computing, home-lab equipment and the small details that make reliable systems work.</p><p>Our notes focus on useful hardware choices and clear explanations rather than chasing specifications for their own sake.</p>","status":"published","published_at":"2024-06-15T09:00:00.000Z"}]}
JSON
  curl -fsS -X POST "$BASE/ghost/api/v3/admin/pages/?source=html" \
    -H 'Accept-Version: v3.0' -H 'Host: linkvortex.ttp' -H 'Origin: http://linkvortex.ttp' \
    -H 'Content-Type: application/json' -b "$COOKIE" \
    --data-binary @"$TMP/pages.json" >/dev/null
fi

install -o node -g node -m 0640 /opt/linkvortex/config/ghost-runtime.production.json /var/lib/ghost/config.production.json
touch /var/lib/linkvortex/seed-complete
chown root:root /var/lib/linkvortex/seed-complete
chmod 0600 /var/lib/linkvortex/seed-complete
echo "PASS: Ghost owner, public posts, About page and production configuration seeded through the Admin API."
