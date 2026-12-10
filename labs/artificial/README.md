# HTB Artificial

**Current status:** six-stage reconstruction implemented. PR #217 authoring/writeup validation and the dedicated independent-player six-stage E2E passed. PR #225 also passes normal business acceptance for registration, login/logout, ordinary model inference and same-container restart persistence.

A standalone reconstruction of the original HTB Artificial Linux machine. The Lab preserves the original attack path: TensorFlow HDF5 Lambda deserialization, SQLite credential recovery, SSH, Backrest backup access, and Restic command execution. TryToPwn adds four explicitly documented teaching checkpoints inside existing data structures and security boundaries; it does not add fake Flag endpoints.

## Six Flag stages

1. **Web foothold:** upload a legacy HDF5 Keras model and trigger the real TensorFlow CPU 2.13.1 Lambda deserialization path. The Web Flag is the prefix of the real 64-byte Flask session-signing key supplied to the Gunicorn process.
2. **SQLite model record:** inspect the existing `user` table for a model-review account whose username contains the teaching Flag; that account owns a valid model record in the existing `model` table. No new table or endpoint is added.
3. **SSH user:** recover the original gael MD5 credential and authenticate through OpenSSH to retrieve the original User Flag.
4. **Backrest JWT secret:** use the sysadm-readable backup archive to recover the real 64-byte Backrest JWT signing key (the Flag is its prefix) and crack the Base64-wrapped bcrypt account credential.
5. **Backrest snapshot:** authenticate through an SSH tunnel, create a real Backrest Plan and backup of `/root/scripts`, then use snapshot restore and the signed download flow to retrieve `audit_reference` from the existing `config.json` path.
6. **Root:** use the real Backrest Run Command and Restic `--password-command` behavior to cross the root execution boundary and retrieve the original Root Flag.

The focused Web Challenge assesses stages 1–2. The integrated Linux Challenge progressively assesses all six stages and reuses the same versioned Flag values.

## Normal business functionality

The portal is intentionally a small model-evaluation service, not a general account-management product. Its player-facing business scope is:

| Workflow | Behavior | Acceptance |
|---|---|---|
| Registration | Create an account with username, email and password; reject duplicate accounts | Independent HTTP E2E |
| Login / logout | Authenticate an existing account, expose the correct navigation state, and clear the session on logout | Independent HTTP E2E |
| Model dashboard | Show only the signed-in user's uploaded models | Independent HTTP E2E |
| Model upload | Store an HDF5 model and create its SQLite model record | Independent HTTP E2E |
| Prediction | Load the stored model through the real TensorFlow inference path and render a result | Independent HTTP E2E |
| Restart persistence | After restarting the same target container, retain the learner account, uploaded model records and model files | Post-restart HTTP acceptance |

No billing, team administration, profile editor, password-reset workflow or model deletion module is added: those are not part of the reconstructed model-evaluation workflow. Navigation exposes Login/Register to anonymous visitors and Dashboard/Log out to authenticated users.

## Independent desktop browser review

The audit workflow `.github/workflows/artificial-frontend-review.yml` builds the same target image and runs a separate 1440×1000 Chromium client. It verifies the anonymous home page, registration and duplicate-account feedback, login/logout navigation, the real dashboard, a benign HDF5 model upload and prediction, and per-user model isolation. The review uses only synthetic learner accounts and a benign model; it does not access the seeded teaching account, execute exploit payloads, or read Flag values. Screenshots and a check report are uploaded as a workflow artifact. The final run [#47753886138](https://github.com/10010100111000/AttackBoxModule/actions/runs/47753886138) passed all 80 checks, including real benign HDF5 upload/inference and cross-account model isolation. Mobile viewport testing is intentionally out of scope.

## Runtime

- Ubuntu 20.04 target; Nginx, OpenSSH, Flask and TensorFlow CPU 2.13.1.
- Flask listens only on `127.0.0.1:5000`; Nginx exposes the application on TCP/80.
- OpenSSH is exposed on TCP/22.
- Backrest 1.7.2 listens only on `127.0.0.1:9898`; Restic is pinned to 0.17.3.
- Backrest runs as root. The backup archive is a regular TAR archive with the original `.tar.gz` filename and is readable by the `sysadm` group.
- The database checkpoint is stored in the existing SQLite user table and linked to a valid model record; the Flag is not kept as a standalone target file.
- The Web and Backrest Flags are prefixes embedded in the complete 64-byte signing keys consumed by the real services; each key retains a random suffix for entropy.

## Fidelity boundaries

- TensorFlow CPU 2.13.1, Backrest 1.7.2, and Restic 0.17.3 are pinned to versions supported by the original evidence.
- The original Flask source is not fully published. Routes, tables and normal behavior are reconstructed from public observations and writeups.
- The Flask session key value, SQLite model-review account, Backrest JWT signing key and root scripts `audit_reference` field are TryToPwn teaching extensions; they use real application data, actual signing keys and an existing root scripts config path.
- The original User and Root Flag paths remain unchanged.
- No container escape, host compromise, nested container, fake TensorFlow execution, mock Backrest API, or test-only backdoor is used.

## Validation

The dedicated `.github/workflows/artificial-e2e.yml` passed on commit `12ea28f21d3c8ae0a5468c0e2e8009d4baa584f4` (CI #47383536316). A separate UID 65534 player completed all six stages against one isolated target, including the real Backrest snapshot restore/download and Restic password-command with a verified UID 0 callback. The target image is 403,301,796 bytes; runtime use was 229.1 MiB and 33 PIDs. The separate player image is 325,672,859 bytes. This repository-level acceptance does not include production Worker deployment.

See [source-lock.json](source-lock.json) and [writeup.md](writeup.md) for source evidence and reconstruction details.

The PR authoring workflow generates or reuses the immutable six-Flag release, synchronizes Challenge answers and generated writeups, and validates their consistency. A successful build/health smoke alone is not considered full acceptance. PR #225's extended independent-player workflow (#47489971685) additionally verifies duplicate-registration rejection, invalid/valid web login, logout/session invalidation, authenticated navigation, benign HDF5 model prediction, and a same-container restart followed by successful login, persisted model listing, prediction and logout.
