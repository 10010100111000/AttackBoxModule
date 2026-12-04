# HTB Artificial

**Current status:** six-stage reconstruction implemented; final independent-player E2E revalidation is pending.

A standalone reconstruction of the original HTB Artificial Linux machine. The Lab preserves the original attack path: TensorFlow HDF5 Lambda deserialization, SQLite credential recovery, SSH, Backrest backup access, and Restic command execution. TryToPwn adds four explicitly documented teaching checkpoints inside existing data structures and security boundaries; it does not add fake Flag endpoints.

## Six Flag stages

1. **Web foothold:** upload a legacy HDF5 Keras model and trigger the real TensorFlow CPU 2.13.1 Lambda deserialization path. The Web Flag is the prefix of the real 64-byte Flask session-signing key supplied to the Gunicorn process.
2. **SQLite model record:** inspect the existing `user` table for a model-review account whose username contains the teaching Flag; that account owns a valid model record in the existing `model` table. No new table or endpoint is added.
3. **SSH user:** recover the original gael MD5 credential and authenticate through OpenSSH to retrieve the original User Flag.
4. **Backrest JWT secret:** use the sysadm-readable backup archive to recover the real 64-byte Backrest JWT signing key (the Flag is its prefix) and crack the Base64-wrapped bcrypt account credential.
5. **Backrest snapshot:** authenticate through an SSH tunnel, create a real Backrest Plan and backup of `/root/scripts`, then use snapshot restore and the signed download flow to retrieve `audit_reference` from the existing `config.json` path.
6. **Root:** use the real Backrest Run Command and Restic `--password-command` behavior to cross the root execution boundary and retrieve the original Root Flag.

The focused Web Challenge assesses stages 1–2. The integrated Linux Challenge progressively assesses all six stages and reuses the same versioned Flag values.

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

The dedicated `.github/workflows/artificial-e2e.yml` builds one target and a separate attacker. The independent player verifies all six Flags through the real player-facing paths, including the Backrest Plan/Backup/Snapshot/Restore/download flow and the root-owned Restic password-command path. Final image size, runtime memory and PID count are recorded only after the new six-stage CI passes.

See [source-lock.json](source-lock.json) and [writeup.md](writeup.md) for source evidence and reconstruction details.

The PR validation workflow generates or reuses the immutable six-Flag release, synchronizes Challenge answers and generated writeups, then runs a separate independent player-side six-stage E2E job. A successful build/health smoke alone is not considered full acceptance.
