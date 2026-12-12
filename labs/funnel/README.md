# Funnel - real-service Docker lab

A single-container reconstruction of the service chain in the supplied Funnel walkthrough. It uses real vsftpd, OpenSSH and PostgreSQL 15; no simulated services or mock database endpoints.

Funnel is a Linux networking fundamentals lab with one database Flag. There is no privilege-escalation stage.

## Flag lifecycle

The committed release Manifest is the source of truth for three representations:

- labs/funnel/flags/releases/<version>.json
- labs/funnel/flags/flag.txt, copied into the target image at build time
- the single `kind: flag` answer in challenges/funnel/Funnel.md

At container startup, the entrypoint imports the baked seed into PostgreSQL and deletes the temporary plaintext copy. It does not generate or rotate a Flag at runtime. Rebuilding the same release reuses its Manifest; a new release version creates a new value.

The current release is 0.1.0. From the repository root, run `python3 scripts/generate_funnel_release.py --version 0.1.0 --check` to verify the committed files without writing. Any future version change must be prepared and reviewed in a PR; CI does not rotate or push Flags. The player image is built separately from acceptance tooling.

## Build and local run

Build the target image:

    docker build -t ttp-funnel:local -f Dockerfile .

Run it only on an isolated lab network. Example local port mappings:

    docker run -d --name funnel-lab \
      -p 127.0.0.1:2121:21 \
      -p 127.0.0.1:2222:22 \
      -p 127.0.0.1:30000-30009:30000-30009 \
      ttp-funnel:local

The FTP passive range is required for passive-mode clients. EPSV is recommended behind NAT. Do not expose this intentionally weak target to the public Internet.

## Healthcheck

The Docker healthcheck verifies:

- FTP and SSH protocol banners respond.
- PostgreSQL is ready on its loopback listener.
- The database Flag table has been initialized.

Inspect the result with:

    docker inspect -f '{{json .State.Health}}' funnel-lab

The ordinary smoke helper is intended for local diagnostics only. PR consistency checks validate committed release metadata separately from the isolated network acceptance script. The isolated service-boundary job verifies startup, listener scope, peer-network rejection, maintenance-client permissions for ordinary interactive accounts, and authentication configuration syntax without querying business data. The network acceptance test also parses the public fixture documents, checks the expected ordinary account with positive and negative authentication controls, inspects its listener view and verifies the committed database Flag. It does not validate independent candidate identity discovery; see `reports/funnel/review.md` for exact commit-specific evidence.

## Implementation notes

- Build stage: temporary Python generates the genuine PDF document.
- Runtime stage: Debian Bookworm slim with real vsftpd, OpenSSH and PostgreSQL 15.
- PostgreSQL is configured to listen only on 127.0.0.1.
- `iproute2` provides ordinary users with `ss` for socket diagnostics.
- PostgreSQL's packaged interactive and data-maintenance clients (`psql`, `pg_dump`, `pg_dumpall`, `pg_restore`) remain installed for initialization and administration. Their actual versioned executables are restricted to root and the postgres group using dpkg-statoverride. Package wrappers may still appear in PATH. This is a tool-availability teaching choice, not an exclusive database access control boundary.
- SSH password authentication and TCP forwarding are enabled for the intended learning path.
- FTP email and PDF are recreated training assets based on the supplied walkthrough; they are not claimed to be original HTB assets.
- Debian's packaged vsftpd version may differ from the version cited by the original walkthrough. This is a service-misconfiguration scenario, not a software-CVE reproduction.

