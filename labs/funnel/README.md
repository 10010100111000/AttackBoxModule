# Funnel - real-service Docker lab

A single-container reconstruction of the service chain in the supplied Funnel walkthrough. It uses real vsftpd, OpenSSH and PostgreSQL 15; no simulated services or mock database endpoints.

## Intended player path

1. Anonymous FTP exposes the mail backup and password-policy PDF.
2. The email identifies team accounts; the PDF discloses the default password.
3. The recovered credential authenticates to the real OpenSSH service as christine.
4. PostgreSQL listens only on 127.0.0.1 inside the target container.
5. SSH local port forwarding exposes that loopback-only service through the authenticated SSH session.
6. The secrets database contains the final flag table.

This scenario has one database Flag. The supplied walkthrough has no privilege-escalation stage, so no artificial User or Root Flag is added.

## Flag lifecycle

The release workflow generates one versioned Flag and synchronizes three representations from the same Manifest:

- labs/funnel/flags/releases/<version>.json
- labs/funnel/flags/flag.txt, copied into the target image at build time
- the single answer in challenges/startpoint/funnel/Funnel.md

At container startup, the entrypoint imports the baked seed into PostgreSQL and deletes the temporary plaintext copy. It does not generate or rotate a Flag at runtime. Rebuilding the same release reuses its Manifest; a new release version creates a new value.

The first merge to main creates the initial 0.1.0 release automatically. For later rotations, dispatch the Funnel versioned Flag release workflow with a new version; reusing a version reuses its Manifest. The player image is built separately from the temporary acceptance client.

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

The ordinary smoke helper is intended for local diagnostics only. The dedicated GitHub Actions E2E verifies the learner path through the target's network services and does not retrieve the Flag with docker exec or target filesystem access.

## Implementation notes

- Build stage: temporary Python generates the genuine PDF document.
- Runtime stage: Debian Bookworm slim with real vsftpd, OpenSSH and PostgreSQL 15.
- PostgreSQL is configured to listen only on 127.0.0.1.
- SSH password authentication and TCP forwarding are enabled for the intended learning path.
- FTP email and PDF are recreated training assets based on the supplied walkthrough; they are not claimed to be original HTB assets.
- Debian's packaged vsftpd version may differ from the version cited by the original walkthrough. This is a service-misconfiguration scenario, not a software-CVE reproduction.

See writeup.md for the discovery-led walkthrough and technical explanation.
