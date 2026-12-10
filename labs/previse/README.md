# Previse

A single-container Linux reconstruction of the HTB Previse machine.

## Scope

- Ubuntu 18.04 target with Apache/PHP, MySQL 5.7 and OpenSSH.
- Real Execute After Redirect behavior in the account creation flow.
- Database-backed file storage and a downloadable website backup.
- PHP `exec()` command injection through the log delimiter.
- MySQL credential reuse, MD5Crypt with the original Unicode salt, SSH and sudo PATH hijacking.
- Two versioned Flags: User and Root.

The target is one container. MySQL listens only on loopback and is not exposed as a player-facing port. Uploaded files are stored as database BLOBs; they are not written to the executable webroot.

## Build and run

```bash
docker build -t trytopwn/previse:dev -f labs/previse/Dockerfile labs/previse
docker run --rm -p 8080:80 -p 2222:22 trytopwn/previse:dev
```

Browse to `http://127.0.0.1:8080/login.php`. The application uses the original Previse workflow and deliberately retains its documented vulnerable boundaries.

## Training-only credentials

The original machine's publicly documented credential values are not reused verbatim. This reconstruction uses isolated training credentials while preserving the original credential-disclosure, hash-recovery, and SSH-reuse mechanics. The application database password is exposed in the backup source; the Linux user's password is represented by the original MD5Crypt/Unicode-salt mechanism and is intended to be recovered through the challenge path.

## Evidence and limitations

See [SOURCE-LOCK.md](SOURCE-LOCK.md) and [research plan](../../docs/research/HTB_PREVISE_RESEARCH.md). The application source is independently reconstructed from public behavior and source excerpts; this is not a byte-for-byte copy of the original HTB VM. Worker deployment and production VPN routing are not part of this Lab.
