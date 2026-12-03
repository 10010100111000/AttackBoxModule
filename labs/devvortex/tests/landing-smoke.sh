#!/bin/bash
set -euo pipefail
base=http://127.0.0.1
for page in index about do portfolio contact; do
  body="$(curl -fsS -H 'Host: devvortex.htb' "$base/$page.html")"
  grep -q 'DEVVORTEX' <<< "$body"
done
for asset in css/bootstrap.css css/style.css css/responsive.css css/owl.carousel.min.css \
             js/jquery-3.4.1.min.js js/bootstrap.js js/owl.carousel.min.js \
             images/hero-bg.jpg images/who-img.jpg; do
  curl -fsS -H 'Host: devvortex.htb' "$base/$asset" -o /dev/null
done
response="$(curl -fsS -H 'Host: devvortex.htb' -X POST "$base/contact.php" \
  --data-urlencode 'kind=contact' --data-urlencode 'name=Visitor' \
  --data-urlencode 'email=visitor@example.invalid' \
  --data-urlencode 'message=Please send details about the studio.')"
grep -q 'Message received' <<< "$response"
test -s /var/lib/devvortex/messages.jsonl
grep -q 'visitor@example.invalid' /var/lib/devvortex/messages.jsonl
response="$(curl -fsS -H 'Host: devvortex.htb' -X POST "$base/contact.php" \
  --data-urlencode 'kind=newsletter' --data-urlencode 'email=subscriber@example.invalid')"
grep -q 'Subscription received' <<< "$response"
test -s /var/lib/devvortex/subscribers.jsonl
grep -q 'subscriber@example.invalid' /var/lib/devvortex/subscribers.jsonl
before="$(wc -l </var/lib/devvortex/messages.jsonl)"
status="$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: devvortex.htb' \
  -X POST "$base/contact.php" --data-urlencode 'kind=contact' \
  --data-urlencode 'name=Visitor' --data-urlencode 'email=invalid-email' \
  --data-urlencode 'message=Hi')"
test "$status" = 422
after="$(wc -l </var/lib/devvortex/messages.jsonl)"
test "$before" = "$after"
echo 'PASS: all five pages, local template assets, two real forms and input rejection'
