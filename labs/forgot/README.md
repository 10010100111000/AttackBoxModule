# Forgot — Helpdesk / Varnish Web Cache Deception Lab

Status: implementation in progress on `lab/htb-forgot`. Full CI #68 passed normal business, reset-token, Varnish cache and SSH User Flag paths. Full CI #71–#73 confirmed that a classifier-approved expression submitted through Helpdesk is evaluated by the real sudo-authorized TensorFlow review process with all four process UID fields set to zero. Full CI #72 and #73 also verified that the parser test receives stdin and actually runs: parser result 42, malicious classifier score 0.825, benign score 0.0. Full CI #73 passed after adding retries to the pinned MySQL and Varnish archive downloads. Latest image size: 614,351,314 bytes; runtime: 452.5 MiB and 264 PIDs. The actual Root Flag read through that same path remains unverified.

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

The current `.github/workflows/forgot-build.yml` builds the single-container target and now includes automated checks for:
- public routes, database seed and authenticated ticket/escalation workflows;
- Host-header reset poisoning, private callback delivery and use of the captured reset token;
- the original `/admin_tickets/static/<path>` wildcard route, Varnish cache response, leaked administrator session cookie and access to the administrator ticket page;
- SSH authentication using the credential recovered from that cached ticket, followed by reading the User Flag;
- the vulnerable TensorFlow parser and six-model XSS classification gate;
- deterministic Doc2Vec feature generation and a benign-input false-positive check;
- Flag file, release manifest, Challenge answer and Challenge mapping consistency in Fast CI.

Full CI #71 and #72 additionally submit a classifier-approved expression through the normal Helpdesk escalation form, connect over SSH as Diego and invoke the real sudo-authorized ML review script. The expression reports the four UID values from /proc/self/status, and CI confirms that all four are zero. This is evidence that the TensorFlow expression is evaluated in the privileged process context.

Full CI #72 attempt 2 also fixed the parser-test stdin handling with `docker exec -i` and explicit output assertions. The log confirms `TTP_TF_PARSER_PASS 42` and `TTP_ML_GATE_PASS 0.825 benign: 0.0`. The latest measured image is 614,237,775 bytes; runtime was 453.2 MiB and 264 PIDs.

The test does not yet read and compare the actual Root Flag through the privileged expression. Release remains blocked until that final retrieval is validated. A successful image build, sudo allowlist check, parser import or standalone parser expression is not proof of Root Flag completion.

The last confirmed full-build baseline before limiting numerical-library thread pools was 614,390,481 bytes for the image and 446.3 MiB / 263 PIDs at runtime (CI #68). A newer full run is queued to measure the thread-limit change; these figures are a baseline, not the current post-change measurement.
