# Funnel - real-service Docker lab

**Audit status:** the independent non-root player E2E passed on the audit branch in [run #49420946509](https://github.com/10010100111000/AttackBoxModule/actions/runs/49420946509). The test now discovers the SSH identity by password-spraying every name in the FTP welcome email, confirms the real vsftpd 3.0.3 banner, checks the local PostgreSQL client boundary, and retrieves the exact database Flag through SSH local forwarding. Target image: 149,818,708 bytes; runtime: 48.04 MiB and 10 PIDs. These audit-branch changes are not merged into main.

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

    docker build -t ttp-funnel:local -f labs/funnel/Dockerfile labs/funnel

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

For executable acceptance details, see [`tests/acceptance.py`](tests/acceptance.py) and [`.github/workflows/funnel-e2e.yml`](../../.github/workflows/funnel-e2e.yml).

## Verified player path

1. Anonymous FTP access reveals the `mail_backup` directory.
2. The real `password_policy.pdf` provides the default password; `welcome_28112022` provides the five candidate employee identities.
3. The independent attacker tries that password against every listed identity over the real SSH service. Only `christine` authenticates.
4. Christine can inspect the real TCP listening sockets and identify PostgreSQL on `127.0.0.1:5432`, but cannot execute the packaged local `psql` client.
5. The attacker cannot connect to TCP/5432 directly. SSH local port forwarding exposes the target's loopback PostgreSQL service through a local attacker-side port.
6. The player authenticates as Christine, enumerates databases, connects to `secrets`, and retrieves the exact Flag from the `public.flag` table.

The dedicated E2E performs the same five-account password spray instead of selecting Christine as a fixture constant. It also verifies that the local PostgreSQL client is unavailable to Christine and that the database port is not reachable directly from the attacker container.

## Source and fidelity

- HTB machine: https://www.hackthebox.com/machines/funnel
- Public walkthrough: https://onebee.blog/blog/htb/funnel/
- The Lab retains the real vsftpd default banner (`220 (vsFTPd 3.0.3)`), anonymous FTP behavior, SSH password authentication and loopback-only PostgreSQL. The runtime base is Debian Bookworm with PostgreSQL 15 rather than the original Ubuntu 20.04 environment; this is a documented OS/database-version reconstruction boundary, not a simulated service.

## Implementation notes

- Build stage: temporary Python generates the genuine PDF document.
- Runtime stage: Debian Bookworm slim with real vsftpd, OpenSSH and PostgreSQL 15.
- PostgreSQL is configured to listen only on 127.0.0.1.
- `iproute2` provides ordinary users with `ss` for socket diagnostics.
- PostgreSQL's packaged interactive and data-maintenance clients (`psql`, `pg_dump`, `pg_dumpall`, `pg_restore`) remain installed for initialization and administration. Their actual versioned executables are restricted to root and the postgres group using dpkg-statoverride. Package wrappers may still appear in PATH. This is a tool-availability teaching choice, not an exclusive database access control boundary.
- SSH password authentication and TCP forwarding are enabled for the intended learning path. The E2E verifies password spraying across the candidate identities, and verifies local port forwarding as the player route to PostgreSQL.
- FTP assets are generated or copied at build time. Passive FTP requires the documented data-port range.

