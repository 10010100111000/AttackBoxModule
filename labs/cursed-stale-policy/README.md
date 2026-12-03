# Cursed Stale Policy

Status: CI-baked versioned Flag and single-instance independent real-browser E2E passed. The intended issue is a cached CSP nonce reused across responses.

## Learning objective

Investigate a CSP analysis service that accepts a script payload for review by an administrator browser. The player must discover how the policy is generated and exposed, then understand the effect of reusing a CSP nonce across responses.

The vulnerable behavior uses real components: Fastify serves the CSP analyser and review routes; Redis stores the cached CSP header, review payloads and callback request history; Bull queues review jobs; Puppeteer launches the installed Chromium browser; the review browser receives a readable administrator Flag cookie and opens the target's XSS review route.

This is an intentionally vulnerable training application, not a claim that a third-party product CVE is being reproduced.

## Build and run

~~~sh
docker build -t ttp-cursed-stale-policy -f labs/cursed-stale-policy/Dockerfile labs/cursed-stale-policy
docker run -d --name cursed-stale-policy --memory 1536m --cpus 2 --pids-limit 384 --security-opt no-new-privileges -p 127.0.0.1:8000:8000 ttp-cursed-stale-policy
docker inspect -f '{{.State.Health.Status}}' cursed-stale-policy
~~~

The administrator Flag is a versioned CI release artifact baked into `/flag.txt`. The real Puppeteer review bot reads that file and places its value in the browser's `flag` cookie; the XSS callback path reveals the cookie to the player. The entrypoint validates the baked value and never accepts Flag environment variables or generates new values.

## Attack-chain acceptance

The dedicated GitHub Actions workflow builds the image and runs an independent player container on an internal-only Docker network. The player checks nonce reuse across pages, reads the cached policy through the public WebSocket action, submits a nonce-bearing review payload, waits for target-local Puppeteer/Chromium, and retrieves the administrator cookie through the application's callback log. The chain runs once against one clean instance with the exact versioned Flag from its Manifest.

The review queue stores each payload under its own job ID before dispatch, so concurrent submissions cannot silently replace one another. The Fastify process and Bull worker share the queue definition, but only the worker process launches Chromium.

## Public navigation and guide markup

The public home and Guidelines pages use direct, visible navigation at all viewport sizes. The previous hamburger button opened an empty offcanvas panel while the Guidelines link sat outside it; the empty control and panel have been removed rather than presenting a nonfunctional menu. The CSP Directive Reference heading uses matching HTML tags. The independent business smoke verifies the home/Guidelines links, return navigation, guide anchor, Vite CSS/JavaScript assets and public images before the original browser exploitation test.

## Scope

This is a Web-only exercise. It does not require Linux privilege escalation or container escape.

The public review editor starts empty and does not prefill a cookie-reading callback payload. Both editors now have explicit accessible labels; the business smoke checks the controls and confirms the XSS textarea is empty. The independent browser E2E constructs its own test payload and still verifies the real nonce-reuse-to-Flag path.
