# HTB Forgot — Research, Implementation and Acceptance

Status: implementation complete on `lab/htb-forgot`. Independent non-root player full-chain E2E passed in Full CI #92 (https://github.com/10010100111000/AttackBoxModule/actions/runs/48474124125). PR #263 is open; all 19 PR-triggered workflows passed on the current head. Merge awaits explicit approval; no GHCR image has been published.

## Selection rationale

Forgot adds two connected Web security scenarios:
- HTTP Host-header password-reset poisoning.
- Web Cache Deception through a real Varnish shared cache and Flask wildcard routes.

It is not a duplicate of Caption:
- Caption focuses on cache poisoning: unkeyed attacker-controlled request data affects a shared cached response.
- Forgot focuses on cache deception: a sensitive authenticated response is made cacheable through path handling and then disclosed to another requester.

## Source and fidelity

Primary writeup: https://0xdf.gitlab.io/2023/03/04/htb-forgot.html  
Independent writeup/source transcript: https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-forgot.md  
Independent implementation-level machine notes: https://github.com/Rogue-1/HTB/blob/74cd967700047a6f1c72aada6c479eadcf96471a/Machines/Linux/Forgot.md

The original custom Flask application source was not found as a complete public upstream repository. Routes, templates, MySQL schema, background visitors, Varnish behavior and the privileged ML script are reconstructed from published source excerpts and independent writeups. This is an evidence-based reconstruction, not a byte-identical VM image. Exact reconstruction boundaries are recorded in `labs/forgot/SOURCE-LOCK.md`.

## Confirmed runtime

| Component | Pinned version | Implementation |
|---|---|---|
| OS / Python | Ubuntu 20.04 / Python 3.8.10 | Original-era runtime |
| Flask / Werkzeug | 2.1.2 / 2.1.2 | Reconstructed Helpdesk application |
| Varnish | 6.2.0 | Built from upstream source |
| MySQL Community Server | 8.0.31 | Official archived package |
| OpenSSH | Ubuntu 20.04 OpenSSH 8.2p1 package series | Real SSH service |
| TensorFlow CPU | 2.6.3 | Vulnerable saved_model_cli parser |
| Gensim / NLTK / scikit-learn | 4.3.2 / 3.8.1 / 0.24.2 | Locally trained deterministic review models |

The ML feature pipeline uses an 18-dimensional Doc2Vec embedding plus eight XSS-related count features, six locally trained classifiers and the original weighted threshold. No serialized models from the public ML-XSS repository are copied into the image. The real TensorFlow 2.6.3 parser call with `safe=False` remains in the privileged path.

## Verified attack path

### Web and SSH

1. The password-reset endpoint builds its URL from the incoming Host header.
2. The reset URL is stored and visited by a background worker. An independent private listener receives the real token in the request path.
3. The token is submitted to the normal reset route to update the seeded support account.
4. A logged-in user submits an administrator review URL containing a `/static` path segment.
5. The administrator review session requests the Flask wildcard route through Varnish. Flask ignores the extra path segment and returns the authenticated administrator page.
6. Varnish marks matching `/static` responses public/cacheable and does not partition the cache by user session. An independent unauthenticated requester receives the cached administrator response and session cookie.
7. The administrator ticket discloses the Diego SSH credential. Real OpenSSH authentication retrieves the User Flag.

The clean-cache control is important: an anonymous request before the administrator visit must not be mistaken for a successful disclosure. CI verifies both the pre-visit control and the post-visit cross-user response.

### Root

Diego's only passwordless sudo allowance is `/opt/security/ml_security.py`. Diego cannot directly read `/root/root.txt`. The script reads escalation reasons from MySQL, computes the six-model XSS score and sends records above the threshold to TensorFlow 2.6.3's `preprocess_input_exprs_arg_string(..., safe=False)`.

A classifier-approved expression reaches the real parser in the sudo-authorized process. The final player-path expression reads the actual `/root/root.txt` content and prints it from UID 0. CI compares the exact output value with the immutable 0.1.0 release Manifest; the separate root-only canary and SHA-256 check are retained as additional controls.

## Skill mapping

The following mappings are validated by the independent player E2E:

- `http_host.password-reset-poisoning`
- `http_host.cache-interaction`
- `cache_deception.sensitive-response`
- `cache_deception.multi-user`
- `information_disclosure.chain-credential`
- `service_pivot.ssh-credential` (supplemental cross-cutting tag, outside the 31-topic Academy denominator)

The following are deliberately **not** claimed:
- `cache_deception.delimiter-confusion`: the demonstrated distinction is the `/static` cache rule versus Flask wildcard routing; no separate delimiter parser differential is established.
- `cache_deception.normalization`: the backlog's normalization objective remains open.
- `auth_session.password-reset`: Host-derived reset-link poisoning is verified, but token expiry, one-time-use and identity-binding semantics are not being represented as a separately verified skill.

## Single-container topology and boundaries

One Linux Docker container is the Lab target:
- Varnish listens on TCP/80.
- Flask/Werkzeug listens only on 127.0.0.1:8080.
- MySQL is loopback-only.
- The reset-link visitor and authenticated administrator review process run as supervised local processes.
- OpenSSH listens on TCP/22.
- No database, Flask, Varnish management or internal bot endpoint is separately published.
- No second target, privileged container, Docker Socket, host PID namespace, host mount or container escape is used.

CI verifies that the reset visitor reaches an independent listener through the Docker bridge gateway. Production VPN routing and ACL behavior for a player's VPN-reachable callback remains a deployment integration check and is not claimed as CI evidence. Worker deployment is out of scope.

## Acceptance evidence

Full CI #92 passed on commit `544cb20c30d50f7e08b15da06a1e840f9ed81328`:

1. Flag files, immutable release Manifest, Challenge answers, Challenge mapping and generated Writeups are consistent.
2. Public Helpdesk routes, seeded users/tickets and normal authenticated ticket/escalation workflows pass.
3. A clean-cache request before the administrator visit does not disclose the administrator page.
4. The administrator review bot visits the wildcard `/admin_tickets/static/<path>` route; an independent unauthenticated requester receives the cached administrator response and session cookie.
5. The Host-header reset URL reaches an external CI-runner listener through the Docker bridge gateway; the captured token works through the normal reset route.
6. The recovered ticket credential authenticates to real OpenSSH and retrieves the exact User Flag.
7. The sudo-authorized TensorFlow 2.6.3 parser executes the ML-approved expression as UID 0 and retrieves the exact Root Flag; its value matches the release Manifest.
8. The official TensorFlow 2.6.4 `saved_model_cli.py` source passes a negative control: the patched default parser rejects an executable expression. This is a source-level patched CLI regression check, not a second installed 2.6.4 target image.
9. Normal service and database state survive a target-container restart.
10. The image and steady-state runtime are measured: 614,384,547 bytes, 430.0 MiB, 262 PIDs.

Full CI run: https://github.com/10010100111000/AttackBoxModule/actions/runs/48474124125

## Current delivery state

- Branch: `lab/htb-forgot`
- Main synchronization: latest `main` at `84b5e434ec124c6d9f5ce5aed9389be0e8bdf798` is the first parent of sync commit `544cb20c30d50f7e08b15da06a1e840f9ed81328`; the prior branch head `c0b99f756909bc91d9d74a14a7f92c24bc9b73fb` is the second parent. The branch is 0 commits behind main.
- Full-chain E2E: passed.
- Fast checks: Fast CI #33 passed; Web Curriculum #2183 passed; Writeup consistency #468 passed; image build/startup smoke #2086 passed; OverGraph regression #172 passed. All 19 PR-triggered workflows on the current head passed.
- Manual human review: not recorded.
- PR/review/merge: PR #263 is open and awaiting review/merge; GHCR is not published.
- GHCR: not published.
- Worker deployment: not tested or claimed.
