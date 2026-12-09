# HTB Forgot — Research and Design Readiness

Status: implementation in progress on `lab/htb-forgot`; full privileged-stage acceptance remains pending.

## Selection rationale

Forgot is selected as the next Web-coverage Lab because it adds two distinct scenario families:
- HTTP Host header password-reset poisoning.
- Web Cache Deception through a real Varnish shared cache and Flask wildcard routes.

This is not a duplicate of Caption:
- Caption focuses on cache poisoning: attacker-controlled unkeyed request data affects a shared cached response.
- Forgot focuses on cache deception: a sensitive authenticated response is made cacheable through path handling and then disclosed to another user.

## Source and behavior evidence

Primary writeup: https://0xdf.gitlab.io/2023/03/04/htb-forgot.html
Independent writeup/source transcript: https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-forgot.md
Independent implementation-level machine notes: https://github.com/Rogue-1/HTB/blob/74cd967700047a6f1c72aada6c479eadcf96471a/Machines/Linux/Forgot.md

Documented target stack:
- Ubuntu 20.04.5
- Python 3.8.10
- Flask / Werkzeug 2.1.2
- Varnish 6.2
- MySQL 8.0.31
- OpenSSH 8.2p1
- TensorFlow 2.6.3 (reported by independent walkthroughs; pin and verify during implementation)

### Web path

1. The password-reset endpoint constructs the reset URL from the incoming Host header.
2. The application stores reset links for a background/admin bot to visit.
3. The app has wildcard routes for /tickets and /admin_tickets. Additional path segments still render the same authenticated page.
4. Varnish's VCL hashes requests containing /static and marks matching backend responses public/cacheable. The bot's authenticated response can therefore be cached and served to a different requester.
5. The admin ticket content discloses the SSH foothold credential.

The exact VCL, Flask routes, bot scheduling/trigger behavior, cache key, Cookie handling, and TTL must be recovered/verified from the available source evidence and exercised against the built image. Do not describe the behavior as generic “cache poisoning.”

### Root path

The sudo-authorized ML-XSS review script reads queued escalation reasons from MySQL and runs a set of classifiers. It imports TensorFlow's `preprocess_input_exprs_arg_string` and invokes it with `safe=False`, which reaches unsafe Python expression evaluation in the affected TensorFlow implementation. The original chain inserts an escalation record and reaches the real script; do not replace this with a fake root endpoint or hard-coded Flag response.

## Skill mapping (candidate mappings, not yet verified)

- `http_host.password-reset-poisoning`: primary, pending player E2E.
- `http_host.cache-interaction`: primary, pending cache-key/Host interaction verification.
- `cache_deception.sensitive-response`: primary, pending two-session proof.
- `cache_deception.multi-user`: primary, pending independent-user response proof.
- `cache_deception.delimiter-confusion`: candidate only; verify exact Varnish/Flask path parsing before claiming.
- `auth_session.password-reset`: do not claim solely from Host poisoning; separately verify token expiry, one-time use, identity binding and reset authorization.

## Single-container Docker topology

One Linux container, one Lab target:
- Varnish listens on external TCP/80.
- Flask/Werkzeug listens only on 127.0.0.1:8080.
- MySQL listens only on loopback.
- Admin bot is a supervised local process and uses the target's lab-reachable interface when visiting queued links.
- OpenSSH listens on TCP/22.
- No database, Flask, Varnish management, or internal bot endpoint is published separately.
- No second target, container escape, or external dependency is required by the intended path.

The bot must be able to reach the player's VPN-reachable callback address through the Lab network. Verify route/ACL behavior without exposing a public target port. Preserve one shared Host/cache identity between bot and player.

## Dependency and image-size risk

The ML stage is the primary build risk:
- Historical app script imports TensorFlow, NumPy, pandas, scikit-learn, NLTK, gensim and MySQL client libraries.
- The public ML-XSS-Detection project provides model-generation code and serialized assets, but its repository has no discovered LICENSE. Do not copy its model files until licensing/provenance is resolved.
- Train compatible local model artifacts from permitted data or create a minimal real model pipeline that retains the original vulnerable TensorFlow call path; disclose any reconstruction boundary.
- Candidate versions reported by public sources include TensorFlow 2.6.3 and Python 3.8.10. Check the TensorFlow 2.6.3 NumPy constraint against the original ML project requirements (which list NumPy 1.20.2 and older sklearn/gensim). Resolve via a reproducible lock; do not silently upgrade TensorFlow to a fixed version.
- Test the CPU-only TensorFlow 2.6.3 wheel as a size optimization, but do not assume binary compatibility or exploit behavior until verified.
- Record image compressed/uncompressed size, cold start, steady RSS, PID count and healthcheck readiness.

## Acceptance gates before design is promoted to implementation

1. Source review confirms Flask wildcard routes, Host-derived reset link, admin bot workflow, and exact Varnish VCL.
2. Two independent browser/client identities prove the private admin response is cached and readable cross-user; a clean-cache control must fail.
3. Host poisoning proof demonstrates the bot requests the attacker-controlled reset origin without using a mock mail API.
4. Bot callback can reach a player-controlled VPN address over the intended Lab network.
5. TensorFlow 2.6.3 unsafe parser call is demonstrated with a non-destructive UID proof (CI #71–#73 confirm all four process UID fields are zero). CI #72 and #73 confirm the parser receives stdin and executes the test expression (42), and the six-model gate scores the malicious sample at 0.825 versus 0.0 for benign text. CI #73 also passes with transient-download retries enabled for the pinned MySQL and Varnish archives. A patched-version negative control and exact Root Flag read through the same path remain pending.
6. Full dependency lock resolves on the target base; model asset licensing/provenance is acceptable.
7. Normal login, reset, tickets, escalation and admin review flows work without exploiting the bug.
8. One-container Docker build passes healthcheck and restart persistence requirements.
9. Only after full player-side E2E should validated_skills be added to the curriculum machine record.

## Workflow gate

Implementation is already active on `lab/htb-forgot`. Keep Forgot as the only active Lab in this workstream. Do not create a PR or publish an image until the privileged TensorFlow path has a safe, repeatable player-side acceptance result, the Challenge/Flag mapping checks pass, and the branch has been reconciled with the latest `main`. Worker deployment remains out of scope for this Lab build.
