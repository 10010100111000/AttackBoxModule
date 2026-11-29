# Funnel — Discovery-led writeup

## 1. Reconnaissance

Identify the exposed network services first. The target provides FTP and SSH; PostgreSQL is not directly exposed as a reachable network service.

    nmap -sC -sV -p 21,22 <TARGET>

The FTP service permits anonymous access. Inspect its directory listing rather than assuming it is only a banner.

## 2. Browse the FTP backup

    ftp <TARGET>
    # Name: anonymous
    ftp> ls
    ftp> cd mail_backup
    ftp> ls
    ftp> get welcome_28112022
    ftp> get password_policy.pdf

Read the email to identify the team's accounts. Inspect the PDF password policy and compare its default-credential guidance with the usernames disclosed in the email.

The combination reveals an SSH account and its initial password. The clue is distributed across two ordinary business documents rather than exposed in a dedicated challenge endpoint.

## 3. Verify SSH access

    ssh christine@<TARGET>

Once connected, inspect local services and listening addresses. PostgreSQL is bound to the loopback interface, so a direct connection from the AttackBox cannot reach it.

## 4. Create an SSH local port forward

Open a second terminal on the AttackBox and forward a local port to the target's loopback-only PostgreSQL listener:

    ssh -N -L 127.0.0.1:1234:127.0.0.1:5432 christine@<TARGET>

The first 127.0.0.1 binds the listening port on the AttackBox. The second is resolved by the SSH server on the target, where PostgreSQL is listening.

The database remains inaccessible directly from the lab network. SSH carries the database connection through the authenticated session.

## 5. Query PostgreSQL through the tunnel

In another AttackBox terminal, connect to the forwarded local port:

    psql -h 127.0.0.1 -p 1234 -U christine -d secrets

Inspect the available tables and retrieve the value stored in the flag table.

## 6. Root cause and lessons

This scenario combines several independent configuration weaknesses:

- Anonymous FTP exposes internal backup material.
- A password policy document discloses a reusable default credential.
- The credential remains valid for SSH.
- PostgreSQL is correctly restricted to loopback, but SSH port forwarding is available to the compromised account.
- The database account can read the challenge record.

The intended lesson is not to expose PostgreSQL publicly. The network restriction works as configured; the weakness is credential disclosure and the legitimate SSH tunnel that turns the local-only database into an authenticated, reachable service.

## 7. Scope and fidelity

The target uses real vsftpd, OpenSSH and PostgreSQL services. The FTP email and PDF are recreated training assets based on the supplied Funnel walkthrough; they are not claimed to be original HTB assets. The Debian-packaged vsftpd release may differ from the upstream version cited by the original walkthrough. This is a service-misconfiguration scenario, not a software-CVE reproduction.

There is no Linux privilege-escalation stage in the supplied path. The database Flag is the sole objective; no artificial User or Root Flag is added.
