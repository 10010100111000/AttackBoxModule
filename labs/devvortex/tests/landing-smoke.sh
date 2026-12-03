#!/bin/bash
set -euo pipefail
base=http://127.0.0.1
pages=(index about do portfolio contact)
for page in "${pages[@]}"; do
  body="$(curl -fsS -H 'Host: devvortex.trytopwn.test' "$base/$page.html")"
  grep -q 'DEVVORTEX' <<< "$body"
  for destination in "${pages[@]}"; do
    grep -Fq "href=\"$destination.html\"" <<< "$body" || {
      echo "Missing public navigation from $page.html to $destination.html" >&2
      exit 1
    }
  done
  if grep -Eq 'href=""|action=""' <<< "$body"; then
    echo "Empty link or form action in $page.html" >&2
    exit 1
  fi
  grep -Fq 'action="/contact.php" method="post"' <<< "$body" || {
    echo "Newsletter form is not connected on $page.html" >&2
    exit 1
  }
  grep -Fq 'name="kind" value="newsletter"' <<< "$body"
  grep -Fq 'name="email"' <<< "$body"
done
contact_page="$(curl -fsS -H 'Host: devvortex.trytopwn.test' "$base/contact.html")"
grep -Fq 'name="kind" value="contact"' <<< "$contact_page"
grep -Fq 'name="name"' <<< "$contact_page"
grep -Fq 'name="message"' <<< "$contact_page"
for asset in css/bootstrap.css css/style.css css/responsive.css css/owl.carousel.min.css \
             js/jquery-3.4.1.min.js js/bootstrap.js js/owl.carousel.min.js \
             images/hero-bg.jpg images/who-img.jpg; do
  curl -fsS -H 'Host: devvortex.trytopwn.test' "$base/$asset" -o /dev/null
done
response="$(curl -fsS -H 'Host: devvortex.trytopwn.test' -X POST "$base/contact.php" \
  --data-urlencode 'kind=contact' --data-urlencode 'name=Visitor' \
  --data-urlencode 'email=visitor@example.invalid' \
  --data-urlencode 'message=Please send details about the studio.')"
grep -q 'Message received' <<< "$response"
test -s /var/lib/devvortex/messages.jsonl
grep -q 'visitor@example.invalid' /var/lib/devvortex/messages.jsonl
response="$(curl -fsS -H 'Host: devvortex.trytopwn.test' -X POST "$base/contact.php" \
  --data-urlencode 'kind=newsletter' --data-urlencode 'email=subscriber@example.invalid')"
grep -q 'Subscription received' <<< "$response"
test -s /var/lib/devvortex/subscribers.jsonl
grep -q 'subscriber@example.invalid' /var/lib/devvortex/subscribers.jsonl
before="$(wc -l </var/lib/devvortex/messages.jsonl)"
status="$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: devvortex.trytopwn.test' \
  -X POST "$base/contact.php" --data-urlencode 'kind=contact' \
  --data-urlencode 'name=Visitor' --data-urlencode 'email=invalid-email' \
  --data-urlencode 'message=Hi')"
test "$status" = 422
after="$(wc -l </var/lib/devvortex/messages.jsonl)"
test "$before" = "$after"
echo 'PASS: five pages, cross-page navigation, newsletter/contact form markup, local assets and input rejection'
