# Forgot — Helpdesk / Varnish Web Cache Deception Lab

Status: implementation in progress on `lab/htb-forgot`.

Main synchronization: merged `main` at `7bf3f76`; this branch is now 0 commits behind main. Successful Full CI #71–#74 and #77–#79 verify the normal attack chain through the sudo-authorized TensorFlow review process, including a classifier-approved expression executing with all four process UID fields set to zero. Full CI #74 verifies the reset-token callback from an independent CI-runner listener. Full CI #77–#79 verify the clean-cache control, administrator cache leak, Diego sudo boundary, and database/service persistence after container restart. Full CI #79 also asserts the pinned Varnish, MySQL, Python and TensorFlow versions and `PYTHONHASHSEED=42`. Full CI #81 verified that the vulnerable expression reads the actual Root Flag and its in-process SHA-256 matches the release file. A patched TensorFlow 2.6.4 CLI-source negative control is the remaining technical acceptance check.

## Source and fidelity

- HTB machine: https://www.hackthebox.com/machines/forgot
- Primary technical reference: https://0xdf.gitlab.io/2023/03/04/htb-forgot.html
- Independent source-level walkthrough: https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-forgot.md

The original custom Flask source was not found as a complete upstream repository. Routes, templates, database schema, background link visitors, Varnish behavior and privileged script are reconstructed from published source excerpts and independent writeups. This is not represented as an original VM disk image.

| Layer | Pinned version | Implementation |
|---|---|---|
| OS / Python | Ubuntu 20.04 / Python 3.8.10 | Original-era runtime |
| Flask / Werkzeug | 2.1.2 / 2.1.2 | Reconstructed support portal |
| Varnish | 6.2.0 | Compiled from upstream source |
| MySQL | 8.0.31 | Official archived Community Server package |
| OpenSSH | Ubuntu 20.04 OpenSSH 8.2p1 package series | Real SSH service |
| TensorFlow CPU | 2.6.3 | Original vulnerable saved_model_cli parser path |
| ML features | Gensim 4.3.2 / NLTK 3.8.1 | 18-dimensional Doc2Vec plus eight XSS feature counts |
| ML models | scikit-learn 0.24.2 | Six deterministic classifiers trained locally |

The original review design uses a Doc2Vec embedding plus eight XSS feature counts, six classifiers and a weighted threshold. The implementation reproduces that feature shape with an 18-dimensional Doc2Vec model and trains compatible classifiers at image build from lab-authored examples. Public model artifacts in the MIT-licensed https://github.com/Rohith-Reddy-Y/AI-ML_for_Networking repository were not copied because that project currently targets Python 3.11 / scikit-learn 1.7.0, while this target must retain Python 3.8 and TensorFlow CPU 2.6.3. The privileged script keeps the original six-model weights and calls the real TensorFlow 2.6.3 `preprocess_input_exprs_arg_string(..., safe=False)` implementation.

## Original attack components

1. **Host-header password-reset poisoning:** `/forgot` derives the reset URL host from the incoming `Host` header and stores the resulting tokenized URL.
2. **Reset-link visitor:** the background process reads pending reset URLs and visits private lab callback addresses. The callback receives the real reset token; the token can then be submitted to the normal `/reset` route.
3. **Authenticated administrator review:** a separate persistent administrator session visits links submitted through the escalation form.
4. **Varnish Web Cache Deception:** submit `http://forgot.trytopwn.test/admin_tickets/static/<arbitrary>` through the escalation form. The wildcard `/admin_tickets/<path:path>` route ignores the suffix and returns the administrator page. Varnish 6.2 sees `/static`, hashes the URL and caches the response, including its `Set-Cookie: session=...` header, without varying on the session cookie.
5. **SSH foothold:** request that exact URL only after the administrator visitor has filled the cache. The anonymous response discloses the cached administrator page, its session cookie and the infrastructure ticket containing Diego's SSH credential.
6. **Root path:** Diego can run `/opt/security/ml_security.py` through sudo. The script loads the six classifiers, reads `escalate.reason`, applies the original weighted score and passes qualifying XSS-marked input to the vulnerable TensorFlow parser. The reason must contain both an expression and an XSS marker so the classifier passes it to TensorFlow.

The reset callback and administrator review are distinct queues in the background process. The administrator review request goes through Varnish, not directly to Flask.

## Services

- TCP/80: Varnish 6.2.0, forwarding to Flask on 127.0.0.1:8080.
- TCP/22: OpenSSH for `diego`.
- MySQL, Flask and Varnish management remain loopback-only.
- `scripts/admin_bot.py`: reset-link visitor plus authenticated administrator review session.
- The reset visitor only follows private lab callback IPs. Players must make their callback listener reachable from the target's Lab network.
- The target resolves `forgot.trytopwn.test` to loopback internally. Players map `forgot.trytopwn.test` to the Lab target IP.

## Player challenges

| Challenge | Stage |
|---|---|
| `challenges/forgot-web/Helpdesk Review.md` | User Flag |
| `challenges/forgot-root/System Review.md` | Root Flag |

## Normal application functionality

Public landing page, About, Help and Service Status; login/logout; password recovery; authenticated workspace; ticket history; escalation submission; administrator ticket review. Forms and data operations use Flask and MySQL.

## Local build

```sh
docker build --pull -t ttp-forgot:local -f labs/forgot/Dockerfile labs/forgot
docker run --rm --name forgot --add-host=forgot.trytopwn.test:127.0.0.1 -p 127.0.0.1:2222:22 -p 127.0.0.1:8080:80 ttp-forgot:local
```

Map `<target-ip> forgot.trytopwn.test` in the player's hosts file and browse to `http://forgot.trytopwn.test:8080/` for the local port-mapped run.

## Validation status

The current `.github/workflows/forgot-build.yml` builds the single-container target and automatically checks:
- public routes, database seed and authenticated ticket/escalation workflows;
- Host-header reset poisoning, private callback delivery and use of the captured reset token;
- an external CI-runner callback listener reached through the Docker bridge gateway;
- the clean-cache control before the administrator visit, followed by the original `/admin_tickets/static/<path>` Varnish cache leak to an unauthenticated requester;
- the leaked administrator session cookie and access to the administrator ticket page;
- SSH authentication using the credential recovered from the cached ticket, followed by reading the User Flag;
- the real sudoers permission boundary: Diego cannot read the protected Root Flag directly and can invoke only the designated ML review script without a password;
- the vulnerable TensorFlow parser, six-model XSS gate, repeated feature-inference consistency and a benign-input score below the 0.5 threshold;
- service health and database record persistence after restarting the target container;
- Flag file, release manifest, Challenge answer, Challenge mapping and machine-catalog consistency in Fast CI.

Full CI #78–#81 recorded stable model behavior after pinning the Python hash seed:
- TensorFlow parser output: `42`;
- malicious test sample score: `1.0`;
- Root Flag read-expression score: `0.85`;
- benign test sample score: `0.0`.

Full CI #79 and #81 asserted the runtime versions directly:
- Varnish `6.2.0`;
- MySQL `8.0.31`;
- Python `3.8.10`;
- TensorFlow `2.6.3`;
- `PYTHONHASHSEED=42`.

Full CI #81 also compared the SHA-256 of the bytes read from `/root/root.txt` by the privileged expression against the release Flag file; the comparison passed. Latest image size: `614,386,925` bytes; runtime: `430.3 MiB`, `263` PIDs.

Full CI #81 verified the final Root Flag retrieval: the vulnerable TensorFlow expression reads `/root/root.txt` in the UID 0 process, computes its SHA-256 there, and CI compares that digest with the release Flag file. The exact bytes match. The separate Root-only Canary also remains verified. A patched TensorFlow 2.6.4 CLI-source negative control has now been added to Full CI and is pending its first run.
