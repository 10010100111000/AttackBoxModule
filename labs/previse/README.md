# Previse

A single-container Linux reconstruction of the HTB Previse machine.

## Scope

- Ubuntu 18.04 target with Apache/PHP, MySQL 5.7 and OpenSSH.
- Real Execute After Redirect behavior in the account creation flow.
- Database-backed file storage and a downloadable website backup.
- PHP `exec()` command injection through the log delimiter.
- MySQL credential reuse, MD5Crypt with the original Unicode salt, SSH and sudo PATH hijacking.
- Five versioned Flags across the HTTP response, backup archive, Web service identity, SSH user and Root boundaries.
- The first three Flags are explicit TryToPwn teaching extensions; the original User and Root privilege-boundary Flags remain intact.

The target is one container. MySQL listens only on loopback and is not exposed as a player-facing port. Uploaded files are stored as database BLOBs; they are not written to the executable webroot.

## Build and run

```bash
docker build -t trytopwn/previse:dev -f labs/previse/Dockerfile labs/previse
docker run --rm -p 8080:80 -p 2222:22 trytopwn/previse:dev
```

Browse to `http://127.0.0.1:8080/login.php`. The application uses the original Previse workflow and deliberately retains its documented vulnerable boundaries.

## Credential fidelity

The original public `m4lwhere` MD5Crypt hash and its RockYou-recoverable password are preserved: `$1$🧂llol$DQpmdvnb7EeuO6UaqRItf.` / `ilovecody112235!`. This keeps the original Unicode-salt hash-recovery and SSH credential-reuse stages solvable with the standard RockYou wordlist. The database root password and all Flag values are reconstruction-specific. Three additional teaching Flags mark the protected HTTP response, a deployment note inside the downloadable backup, and a private artifact readable by the Web service account. These are not claimed to be original HTB flags. The database credential is intentionally disclosed in the generated backup's `config.php`.

## Progressive Challenge path

- **Previse Web**: HTTP response Flag, backup archive Flag, and Web service-identity Flag, with short question Quizzes about HTTP status/headers, backup configuration, and the Web process identity.
- **Previse User**: repeats the three Web Flags, adds the original User Flag, and checks understanding of the MD5Crypt password-hash format.
- **Previse Root**: repeats all earlier Flags, adds the original Root Flag, and checks the role of PATH in executable lookup.

Question Quizzes are factual learning checkpoints, not additional Flag stages. The E2E suite verifies each distinct Flag acquisition boundary once; repeated Flag answers across Challenges reuse that evidence.

## Evidence and limitations

See [SOURCE-LOCK.md](SOURCE-LOCK.md) and [research plan](../../docs/research/HTB_PREVISE_RESEARCH.md). The application source is independently reconstructed from public behavior and source excerpts; this is not a byte-for-byte copy of the original HTB VM. Worker deployment and production VPN routing are not part of this Lab.
