# HTB Paper — Implementation Report

> Internal implementation and acceptance record. Not player-facing material.

## Target layout

Single Docker image, based on CentOS Linux 8.5.2111. Public services:

- TCP/22: OpenSSH
- TCP/80: Apache default vhost, office.paper WordPress and chat.office.paper reverse proxy
- TCP/443: Apache TLS default vhost

Rocket.Chat binds to 127.0.0.1:48320. MongoDB and MariaDB are loopback/socket-only.

## Implemented components

- Apache 2.4.37, PHP 7.2 and WordPress 5.2.3.
- Rocket.Chat 3.18.2, MongoDB 4.0.28.
- Hubot 3.3.2, hubot-rocketchat 2.0.0, SDK 0.2.9 and pinned Asteroid 0.6.1.
- CentOS 8 OpenSSH and Polkit 0.115-11.el8.
- WordPress seed content includes ordinary public content, a comment and an unpublished draft.
- Recyclops has help, directory listing and file-read commands. File reads execute under the bot service identity and rely on OS file permissions.

## Flag boundaries

- User Flag is stored at /home/dwight/user.txt and is readable only by Dwight.
- Root Flag is stored at /root/root.txt and is readable by container root.
- Version Manifest: labs/paper/flags/releases/0.1.0.json.
- The image copies the versioned flag files at build time; no runtime Worker injection is used.

## Known validation status at report creation

- The target image build completed in GitHub Actions run 48526957698.
- The run was still in the service health wait step when inspected. Later smoke and player-path steps had not started.
- Static checks run 48526957511 passed on commit d1c992b87c3f5bac1a5f045ed52f5d2056c6aa3f.
- No successful full player-path E2E is established by this evidence.
- The Polkit PoC in the initial implementation was copied from the upstream reference and its actual success against this target was not demonstrated. A PoC invocation alone is not a Root-stage pass.

## Required acceptance before release

1. Confirm default-vhost header behavior and WordPress draft disclosure from an independent HTTP client.
2. Register a normal Rocket.Chat user and verify Recyclops directory listing and file read.
3. Confirm the bot can read its own configuration but cannot read Dwight's User Flag due to Unix permissions.
4. Use the recovered credential over SSH as Dwight and retrieve the exact User Flag.
5. From Dwight's unprivileged SSH session, reproduce the Polkit/AccountsService authorization race. Do not pre-provision the target administrator or modify sudoers.
6. Confirm the exploit-created account authenticates through SSH, belongs to wheel, obtains UID 0 through the existing sudo policy and reads the exact Root Flag.
7. Compare all retrieved values against the version Manifest without printing complete Flags in CI logs.
8. Rerun all checks against the final PR head SHA.

## Scope

This report describes repository implementation only. Worker deployment, production routing and host-level container escape are out of scope.
