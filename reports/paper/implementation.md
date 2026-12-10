# Paper — Implementation Record

> Internal implementation record. Not player-facing material.

## Target layout

Single Docker image, based on CentOS Linux 8.5.2111. Public services:

- TCP/22: OpenSSH
- TCP/80: Apache default vhost, office.paper WordPress and chat.office.paper reverse proxy
- TCP/443: Apache TLS default vhost

Rocket.Chat binds to 127.0.0.1:48320. MongoDB and MariaDB are loopback/socket-only.

## Implemented components

- Apache 2.4.37, PHP 7.2 and WordPress 5.2.3.
- Rocket.Chat 3.18.2, MongoDB 4.0.28.
- Hubot 3.3.2, CoffeeScript 1.12.7, hubot-rocketchat 2.0.0, SDK 0.2.9 and pinned Asteroid 0.6.1.
- CentOS 8 OpenSSH and Polkit 0.115-11.el8.
- WordPress seed content includes ordinary public content, a comment and an unpublished draft.
- Recyclops has help, directory listing and file-read commands. File reads execute under the bot service identity and rely on OS file permissions.

## Flag boundaries

- User Flag is stored at /home/dwight/user.txt and is readable only by Dwight.
- Root Flag is stored at /root/root.txt and is readable by container root.
- Version Manifest: labs/paper/flags/releases/0.1.0.json.
- The image copies the versioned flag files at build time; no runtime Worker injection is used.

## Challenge boundaries

- Office Archive is a Web Security Challenge from the target's initial state through the Dwight User Flag.
- Local Authority is a Linux Privilege Escalation Challenge that also starts from the target's initial state. It includes the full path to the User foothold before the local Polkit stage; it does not depend on completing Office Archive first.
- Per the task-specific requirement, neither Challenge directory contains a player-visible writeup.md. The Lab-level writeup.md is only a third-party reference index.

## Runtime adaptations

- The target does not boot systemd. The image keeps the real AccountsService package but removes its systemd-only D-Bus activation hint so dbus-daemon can start the packaged accounts-daemon executable directly. PAM systemd session hooks and Apache's systemd module are disabled inside this container only.
- Hubot's CoffeeScript CLI dependency is pinned and its local bin directory is added to PATH when the bot starts.

## Runtime constraints

- One unprivileged Docker container; Root means container UID 0 only.
- No privileged mode, host mount, Docker socket, host namespace or extra Linux capabilities.
- Rocket.Chat and databases are loopback-only; only HTTP/HTTPS and SSH are externally reachable.

## Scope

This record describes repository implementation only. Worker deployment, production routing and host-level container escape are out of scope.
