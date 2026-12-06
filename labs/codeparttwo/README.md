# HTB CodePartTwo — TryToPwn Lab

**Status:** merged to `main`; GHCR image published.

## Original target and source fidelity

- HTB: https://www.hackthebox.com/machines/codeparttwo
- Primary independent writeup: https://0x00jeff.github.io/posts/HackTheBox-codeparttwo-writeup-linux-easy/
- The public application archive is reconstructed from the target's observed Flask application. The original extracted app source is not claimed to be an upstream licensed project.
- Runtime pins: Ubuntu 20.04.6, Python 3.8.10, OpenSSH 8.2p1-4ubuntu0.13, Flask 3.0.3, Flask-SQLAlchemy 3.1.1, js2py 0.74, Gunicorn 20.0.4, NPBackup 3.0.1 (build 2025032101) and Restic 0.17.3. The Focal base image is digest-pinned; CI records the installed OS and package versions.
- CVE-2024-28397 is reproduced in the real js2py 0.74 package. `js2py.disable_pyimport()` is retained; it does not make the interpreter a secure sandbox.

## Normal application workflows

| Feature | Route | Expected behavior |
|---|---|---|
| Public landing page | `GET /` | Product information and navigation |
| Register | `GET/POST /register` | Validate and persist a new account |
| Login/logout | `GET/POST /login`, `GET /logout` | Authenticate using the original MD5 verifier and clear session on logout |
| Dashboard | `GET /dashboard` | Require login and list only the current user's saved snippets |
| Run JavaScript | `POST /run_code` | Evaluate submitted JavaScript through real js2py 0.74 |
| Save snippet | `POST /save_code` | Persist a snippet for the logged-in user |
| Load snippet | Dashboard button | Load the selected saved snippet into the editor |
| Delete snippet | `POST /delete_code/<id>` | Delete only a snippet owned by the current user |
| Source download | `GET /download` | Download the reconstructed source ZIP |

The original `/run_code` endpoint does not enforce a session check. This is intentionally preserved because it is part of the original attack surface. Dashboard, save and delete operations retain their session/ownership checks.

The extracted target source contains an unused `reviews.html` and a logged-in Reviews link, but no `reviews` route or Review model. The unsupported Reviews navigation entry is omitted because there is no `reviews` route or Review model; the orphan template is omitted and no artificial review system is added. The original front-end also treated valid false/zero JavaScript results as empty and bound dashboard handlers on the public page; those ordinary UI defects are corrected without changing the vulnerable execution path. The landing page describes only the single-user snippet workflows that actually exist; the source archive remains available as a secondary action rather than the first hero button.

## Browser-facing pages

- The landing page explains only the implemented single-user snippet workflow; Login/Register remain the primary actions.
- The source archive is still available through the real `/download` route, but it is a secondary action below the main landing content rather than the first hero button.
- Login and registration pages have explicit form labels, working cross-navigation and error feedback.
- The Dashboard has an editor, run/save actions, output area, saved-snippet load/delete buttons and an explicit empty state.
- Saved-snippet loading uses an explicit click handler that prevents navigation and loads the selected code into the editor; this is a real UI action, not a dead link.
- The unsupported Reviews route is not linked from the UI because its route and data model do not exist.

## Desktop browser acceptance

The Lab CI starts a temporary non-root Chromium container on the target's isolated Docker network, using a fixed **1440×1000 desktop viewport**. Mobile viewport/device testing is intentionally out of scope. Acceptance covers:

- Landing page sections, primary Login/Register actions and the secondary source ZIP download.
- Registration, duplicate-registration feedback, login errors, successful authentication and cross-navigation.
- Dashboard layout, editor, output area and the empty saved-snippet state.
- Real JavaScript execution for normal results, falsey values (`0`), `null` and error feedback.
- Saving a snippet, loading it back into the editor, deleting it and restoring the empty state.
- Logout and the authenticated Dashboard access boundary.

Screenshots are retained as the `codeparttwo-desktop-browser-evidence` CI artifact. The browser checks run alongside the existing normal-business, persistence and independent Web → User → Root acceptance.

## Three independent Flag checkpoints

| Stage | Identity / boundary | Path | Provenance |
|---|---|---|---|
| Web | `app` process after js2py execution | `/home/app/app/instance/web.txt` | TryToPwn teaching checkpoint; not an original HTB Flag |
| User | Linux user `marco` | `/home/marco/user.txt` | Original user boundary |
| Root | root-only data read through NPBackup | `/root/root.txt` | Original root-protected file; retrieved through a real NPBackup snapshot and `--dump`, not a fake API |

The three stages have separate immutable Flag values in `flags/releases/`. Challenge answers are synchronized by `scripts/generate_codeparttwo_release.py`.

## NPBackup

- NPBackup 3.0.1 source tag: https://github.com/netinvent/npbackup/tree/v3.0.1
- Source commit: `9bf5d82dac286e5c5940088bba336dd525071e90`
- License: GPL-3.0-only. Notices and corresponding-source references must accompany image distribution.
- Restic: 0.17.3, installed and verified by the acceptance CI.
- The `marco` user can modify the real NPBackup config through its original-style `root:marco 0664` ownership/mode. The sudo rule permits the real `npbackup-cli` binary. The Root stage changes the backup source to `/root`, forces a real snapshot, then reads `/root/root.txt` using NPBackup `--dump`.
- The original `repo_uri` is encrypted in the publicly observed config and its backend cannot be independently confirmed. To keep the one-container Lab self-contained, this reconstruction uses a genuine local Restic repository. This is a documented storage-backend adaptation, not a simulated NPBackup service; the vulnerable config path, sudo execution and real snapshot/dump behavior remain intact.

## Three Challenge stages

All three Challenges reuse the same single Docker target:

| Challenge | Flag progression | Learning objective |
|---|---|---|
| `codeparttwo-web` — Online Runtime | Web | Cross the real js2py execution boundary and obtain the `app` process checkpoint |
| `codeparttwo-user` — Local Account | Web → User | Recover the SQLite MD5 verifier, reuse the credential and authenticate over SSH |
| `codeparttwo-root` — Backup Custodian | Web → User → Root | Modify the real NPBackup source path, create a privileged snapshot and dump the root-only file |

The Web Flag is a TryToPwn teaching checkpoint; the User and Root checkpoints represent the original machine's Linux account and protected-data boundaries. Each Challenge has its own generated sibling `writeup.md`; the canonical stage source is `labs/codeparttwo/writeup.md`.

## Published image

The main-branch publisher builds and pushes:

- Latest: `ghcr.io/10010100111000/attackbox-labs:codeparttwo-latest`
- Immutable SHA tag and digest: recorded in the `codeparttwo` entry of `catalog/web-curriculum.json`
- Publisher workflow: [Build and publish lab images](https://github.com/10010100111000/AttackBoxModule/actions/workflows/lab-images.yml)

The `latest` tag is mutable. Use the catalog's immutable tag and digest when pinning a deployment.

## Build and local smoke test

```sh
python3 scripts/generate_codeparttwo_release.py --version 0.1.0
docker build -t ttp-codeparttwo:dev labs/codeparttwo
docker run --rm --name codeparttwo --memory 900m --pids-limit 256 -p 127.0.0.1:18000:8000 -p 127.0.0.1:12224:22 ttp-codeparttwo:dev
```

Web: `http://127.0.0.1:18000/`; SSH: `127.0.0.1:12224`.

## Acceptance boundary

Engineering CI validates build/start/health, normal business flows, account and file permissions, versioned Flag seeds, the NPBackup/Restic installation and the baseline backup repository. Independent player E2E exercises HTTP → real js2py RCE → SQLite offline MD5 recovery → SSH → real NPBackup backup and dump. It does not use `docker exec`, direct target filesystem reads or database inspection to obtain player Flags.

Latest combined acceptance: [GitHub Actions #47489640731](https://github.com/10010100111000/AttackBoxModule/actions/runs/47489640731) passed. The multi-stage runtime image measured **96,164,930 bytes**; a running target measured **64.93 MiB RAM and 6 PIDs** on the CI runner.

**Isolation warning:** the target intentionally exposes unauthenticated command execution. Keep TCP/8000 and TCP/22 inside the dedicated private Lab/VPN network; do not publish either port to the public Internet.

No Worker deployment or container/host escape is in scope.
