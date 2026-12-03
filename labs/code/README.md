# Code — authentic Python editor and Linux backup Lab

**Acceptance:** real image build, Web business and scoped Backy privilege-boundary fixture CI passed. Continuous independent player retrieval of the actual User/Root Flags remains pending and is not claimed. This repository's current production rules do not make offensive full-chain E2E a mandatory merge gate. Single Linux target; Worker deployment remains out of scope.

## Reference and source fidelity

- Original HTB Code: https://0xdf.gitlab.io/2025/08/02/htb-code.html
- The HTB application's original complete repository was not identified as publicly licensed, so its HTTP routes and core features have been independently rebuilt. **Do not claim original HTB app source.**
- Real stack in this Lab: Python 3.11, Flask 3.0.3, Flask-SQLAlchemy 3.1.1 (SQLite), Gunicorn 20.0.4; SSH server; root-owned backup program. The original VM used Ubuntu 20.04/older Python and package versions.
- Source-backed upstream [Backy](https://github.com/vdbsh/backy) Go implementation pinned to commit `7f3a1112d9aed2fdf4ff76bc1442e2751dd9623e`; built from actual source (not a mocked archive service).
- Open-source CodeMirror v5.65.16 is used for local Python syntax highlighting. No external CDN or dead decorative links are required.
- Original backup wrapper's jq string substitution and prefix-only validation are reproduced. This intentionally incorrect path validation is a real shell/Backy interaction, not a fake privileged endpoint.

## Web application fidelity

This Lab uses independently written Flask/SQLAlchemy/Jinja/CSS source for the publicly observable Code editor workflow, not unavailable proprietary HTB source. CodeMirror 5.65.16 is reused as a locally packaged open-source frontend dependency. The OpenSSH server and Go Backy 1.2 are real upstream components, not simulated APIs.

| Visible feature | Route / API | Expected normal result | Acceptance |
| --- | --- | --- | --- |
| Python editor / Run | `GET /`, `POST /run_code` | Execute actual Python source, return stdout and errors | CI passed |
| About | `GET /about` | Working explanatory page and route back to editor | CI passed |
| Registration | `GET/POST /register` | Validate and persist a new SQLite user | CI passed |
| Sign-in / logout | `GET/POST /login`, `GET /logout` | Establish/clear session, persist accounts after restart | CI passed |
| My Codes and load | `GET /codes`, `GET /?code_id=...` | Show only current user's saved snippets | CI passed |
| Save / update / delete | `POST /save_code`, `POST /delete_code/<id>` | Real per-user snippet CRUD, unauthenticated writes blocked | CI passed |
| Editor assets / navigation | `GET /static/...` | Local CodeMirror JS/CSS and Python highlighting without broken CDN dependencies | CI passed |

The original complete application source is not available; the target runs Python 3.11/Flask 3.0.3 rather than Ubuntu 20.04-era versions. Business features were independently reconstructed from observed pages/flows. The original editor has a deliberately small menu; unrelated decorative pages were not invented.

## Functionality implemented

| Web feature | Implementation | Test state |
| --- | --- | --- |
| Homepage/editor | Real local CodeMirror with editable Python source | Passed in native business CI #46993124775 |
| Run/output | Real Python compile/exec within Flask worker, stdout/stderr and tracebacks | Passed in native business CI #46993124775 |
| Restricted keyword rejection | String denylist on submitted Python source, original failure behavior | Passed in native business CI #46993124775 |
| Registration/password login | Real Flask session/SQLAlchemy User rows, MD5 as in original | Passed in native business CI #46993124775 |
| My Codes | Per-user listing of saved SQLAlchemy Code rows | Passed in native business CI #46993124775 |
| Save/edit/delete/reload code | Actual SQLite persistence, ownership checks | Passed in native business CI #46993124775 |
| About and navigation | Real pages and coherent login/logout state | Passed in native business CI #46993124775 |
| Vendor assets | Served by Flask locally, no remote dependency at runtime | Passed in native business CI #46993124775 |
| OpenSSH | Actual Linux users and SSH daemon | Network SSH-2.0 banner and account configuration passed #46996900215 |
| Backup utility | Source-compiled Go Backy + original-style sudo wrapper | Genuine unprivileged archive creation passed #46997389426; Root exploit not independently verified |

The intentional Python execution flaw is NOT a secure sandbox. `exec` runs with actual application module globals (Flask DB objects and imported modules). Run only on an isolated private lab network. Never expose TCP 5000 or TCP 22 to the public Internet.

\n### Pre-existing ordinary content\n\nThe original Code user database includes a `development` row and a normal saved `Test` code snippet; the reconstruction now initializes these at image build time and preserves the original published MD5 verifier values rather than inventing a trivially guessable development password. A genuine tar.bz2 archive of the application directory is also pre-populated under martin's backups directory, matching the historical backup artifact visible in the original environment. These are ordinary business data, not learner-facing hints. CI confirms martin can list this archive and the sample Code row exists.\n\n## Lab stages and Flag locations

Two immutable versioned Flags (v0.1.0) shared by three Challenge documents:

| Flag | Physical location | Privilege |
| --- | --- | --- |
| User | `/home/app-production/user.txt` | root:app-production 0640 |
| Root | `/root/root.txt` | root:root 0600 |

A Web code execution stage obtains the original-style User Flag from the editor account. The seeded SQLite user table contains a separate local account's MD5 credential verifier; that Linux account exists in the container with an SSH service and a narrowly scoped sudo rule for the genuine `/usr/bin/backy.sh` wrapper. Backy's real tar-based archiver operates on a user-supplied JSON task and illustrates a path validation defect. No independent fake Web Flag is introduced.

The generator `python3 scripts/generate_code_release.py --version 0.1.0` creates or reuses the immutable manifest and synchronizes the image seeds and three Challenge quiz answers. Runtime does **not** randomize Flags.

## Build / private test network

```sh
python3 scripts/generate_code_release.py --version 0.1.0
docker build -t ttp-code:dev labs/code
docker network create --internal code-lab
docker run -d --name code --network code-lab --memory 800m --pids-limit 256 ttp-code:dev
docker inspect --format '{{.State.Health.Status}}' code
```

Target services: TCP 5000 (editor), TCP 22 (SSH). Actual player AttackBox and target should share the same dedicated private network. Do not change Worker scheduling.

## Player content and official solutions

The AttackBox parser recognizes one challenge Markdown document at `challenges/<challenge-slug>/<title>.md` and its optional sibling `writeup.md`. A Lab-level `labs/code/writeup.md` is for internal whole-machine research only; it is **not** the automatically imported official solution.

Code has three parser-compatible Challenge directories, all bound by `lab: code` to this one Docker image:

- `challenges/code/Code.md` and `challenges/code/writeup.md` — the cumulative User/Root objective.
- `challenges/code-editor/一行不差.md` and `challenges/code-editor/writeup.md` — the focused User objective.
- `challenges/code-night-shift/夜班守则.md` and `challenges/code-night-shift/writeup.md` — the focused Root objective.

Player stories deliberately omit all hints and attack-route clues. Their `quiz.title` and prompt identify the Flag's owner or business area, not the hidden absolute file path or the means of reaching it. The standardized authoring rules live in `docs/CHALLENGE_AUTHORING_STANDARD.md`. `scripts/verify_code_challenges.py` checks layout, title targets, Flag answers, and sibling writeups against the current parser contract.

## Acceptance / limitations

The dedicated `.github/workflows/code-business.yml` operates one disposable image and checks ordinary HTTP business, registration/login, SQLite persistence across restart, genuine Python execution in the Flask module context, correct image Flag seeds and synchronized quiz answers, original-style archived app data, the OpenSSH service, Unix account permissions and the sudo Backy wrapper.

**Scoped security-path evidence:** [CI #47000074258](https://github.com/10010100111000/AttackBoxModule/actions/runs/47000074258) at `d6a24a77c140` passed a reproducible path-validation boundary test. The tester first creates a harmless root-owned `0600` file outside the allowed backup prefixes, verifies the `martin` account cannot read it, then calls the real `sudo /usr/bin/backy.sh` and checks that Backy archived that fixture through the defective path processing. This demonstrates the privileged-file archive behavior on non-sensitive data, **not** retrieval of `/root/root.txt`. The image's embedded Root Flag is checked directly against the immutable Manifest, and regular users cannot read it directly. HTTP-to-User Flag extraction and SSH-password-to-Root Flag continuous player E2E are still not verified.

Latest measured image: 67,355,907 bytes (about 64.2 MiB); 66.27 MiB RAM; 5 processes. Keep the PR in Draft; do not promote `e2e_ci_status` to passed or publish until the remaining acceptance gate is satisfied.

This original HTB application has a deliberately sparse product surface; ordinary Code features are real rather than filled with invented unrelated modules.
