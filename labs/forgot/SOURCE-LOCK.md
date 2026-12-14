# Forgot Source Lock

## Machine identity
- Platform: Hack The Box
- Machine: Forgot
- OS: Linux
- Difficulty: Medium
- Official page: https://www.hackthebox.com/machines/forgot
- Primary writeup: https://0xdf.gitlab.io/2023/03/04/htb-forgot.html
- Independent source-level transcript: https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-forgot.md

## Confirmed original behavior
- Flask runs on loopback TCP/8080 behind Varnish TCP/80.
- Varnish 6.2 VCL matches URLs containing `/static`, routes them through cache hashing, and marks matching backend responses public with a 240-second browser cache header and a one-day Varnish TTL. The exploitable request is `/admin_tickets/static/<arbitrary>`: the Flask wildcard route ignores the suffix, and the cached authenticated response includes the administrator's `Set-Cookie` session header.
- Flask wildcard routes exist for `/tickets` and `/admin_tickets`; the extra path argument is ignored.
- The password-reset endpoint constructs a reset URL using `request.headers.get('host')`.
- The reset URL is stored in the database and visited by automation, allowing a private player listener to receive the token.
- The escalation review process visits player-submitted helpdesk URLs with an authenticated administrator session. The player must not request the cache URL first; the administrator's response is the object that must populate Varnish.
- The admin ticket table contains the SSH credential used for the `diego` foothold.
- `diego` can run `/opt/security/ml_security.py` as root without a password.
- The script reads `escalate.reason`, scores each record with six classifiers and the original weighted threshold, then imports TensorFlow's `preprocess_input_exprs_arg_string` and calls it with `safe=False` for records classified as XSS.
- TensorFlow 2.6.3's unsafe expression parser is affected by CVE-2022-29216 / GHSA-75c9-jrh4-79mc.

## Pinned runtime
| Component | Version | Source |
|---|---|---|
| Ubuntu | 20.04 | Official Ubuntu image |
| Python | 3.8.10 | Ubuntu focal package |
| Flask | 2.1.2 | PyPI |
| Werkzeug | 2.1.2 | PyPI |
| Varnish | 6.2.0 | https://varnish-cache.org/_downloads/varnish-6.2.0.tgz |
| MySQL Community Server | 8.0.31 | https://downloads.mysql.com/archives/get/p/23/file/mysql-server_8.0.31-1ubuntu20.04_amd64.deb-bundle.tar |
| OpenSSH | 8.2p1 focal package series | Ubuntu focal archive |
| TensorFlow CPU | 2.6.3 | https://pypi.org/project/tensorflow-cpu/2.6.3/ |
| SciPy | 1.7.3 | PyPI; compatible with the Python 3.8 stack |
| scikit-learn | 0.24.2 | PyPI; models trained locally |
| Gensim | 4.3.2 | PyPI; local 18-dimensional Doc2Vec training |
| NLTK | 3.8.1 | PyPI; punkt tokenizer data downloaded during image build |

The TensorFlow CPU 2.6.3 CPython 3.8 manylinux wheel is 177.9 MB; the full TensorFlow wheel is 463.9 MB. The CPU distribution retains the TensorFlow Python module namespace and vulnerable parser. See https://pypi.org/project/tensorflow-cpu/2.6.3/.

## Vulnerability references
- CVE-2022-29216: https://nvd.nist.gov/vuln/detail/CVE-2022-29216
- GitHub advisory: https://github.com/advisories/GHSA-75c9-jrh4-79mc
- Patched TensorFlow CPU 2.6.4: https://pypi.org/project/tensorflow-cpu/2.6.4/

## Reconstruction boundaries
The original custom Flask source was not found as a complete upstream repository. Application routes, templates, MySQL schema, reset-link visitor, administrator review session, Varnish VCL and privileged ML script are reconstructed from independent writeups and source excerpts. The ML-XSS feature pipeline is reconstructed as an 18-dimensional Doc2Vec embedding plus eight count features, followed by the original six-classifier weighted threshold. Six compatible classifiers and the Doc2Vec model are trained locally from lab-authored examples. The public MIT-licensed model repository (https://github.com/Rohith-Reddy-Y/AI-ML_for_Networking) currently targets Python 3.11 and scikit-learn 1.7.0; its serialized model files are not reused in the Python 3.8 / TensorFlow 2.6.3 runtime because that would introduce an unverified pickle compatibility boundary. The real TensorFlow 2.6.3 parser call remains unchanged. The background process implements two separate queues: private callback delivery for password-reset links and authenticated administrator visits for escalation links. This is an evidence-based reconstruction, not a byte-identical copy of the original host.

## Challenge and Flag split (2026-12-13)

- The focused Web Challenge ends at the administrator ticket's `internal_note`; the Web Flag is stored in that database field and appears only in the authenticated administrator page that Varnish incorrectly caches and discloses.
- The integrated System Challenge starts independently from the initial target state and includes the same Web Flag first, then Diego's SSH User Flag, then the Root Flag from the privileged TensorFlow review path.
- The Web-only Challenge does not require SSH. The integrated Challenge repeats the Web stage from a clean start; it does not depend on completion state from the Web-only Challenge.
- The Web Flag is supplied to the target initialization process from the immutable Release Manifest at image build. The database initializer inserts it into the seeded administrator ticket's internal note. It is not a separate public route or a player-readable seed file.
- PR #263 merged as `587b380cb236fd061ba4e23be15cdfa679812fc1`; PR #354 merged the Challenge split as `20afce0cd4868d9e7aa459093240b59ff51b0a87`. The main image workflow published `forgot-latest` and `forgot-sha-20afce0cd486` with digest `sha256:1bf2421e136ae38664c60fa249e82cfbf4c1deb62ca32b1b929977a8a9440e1b`.

## Final acceptance evidence
- Full independent non-root player full-chain E2E: https://github.com/10010100111000/AttackBoxModule/actions/runs/48474124125
- Current audit-branch sequential reset-to-root E2E: https://github.com/10010100111000/AttackBoxModule/actions/runs/49416150769
- The current E2E creates the initial Robert password from runtime randomness, verifies the retired fixed placeholder does not authenticate, captures the Host-header-poisoned reset token at an external callback, resets the account, and uses that new password for the same subsequent player session.
- The same player path then obtains the Web Flag from the Varnish-cached administrator ticket, retrieves Diego's SSH credential, reads the User Flag through SSH, and reads the exact Root Flag through the sudo-authorized TensorFlow 2.6.3 expression parser. All three values are checked against the immutable Release Manifest.
- Fast checks #208: https://github.com/10010100111000/AttackBoxModule/actions/runs/49416150776
- Current measured target image: 614,332,021 bytes; steady-state memory 430.6 MiB; 262 PIDs.
- The test reads the exact Root Flag value through the vulnerable TensorFlow 2.6.3 parser in the sudo-authorized UID 0 process and compares it with the immutable release Manifest.
- Official TensorFlow 2.6.4 `saved_model_cli.py` source negative control passed: the patched default parser rejects the executable-expression sample. This is a source-level regression check, not an installed 2.6.4 image test.
- Runtime measurement: 614,384,547-byte image; 430.0 MiB steady-state memory; 262 PIDs.
