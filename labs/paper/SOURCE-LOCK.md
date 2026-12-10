# Paper Source Lock

## Original machine

- Platform: Hack The Box
- Name: Paper
- Difficulty: Easy
- OS: Linux / CentOS 8.5.2111
- Official page: https://www.hackthebox.com/machines/Paper
- Primary technical reference: https://0xdf.gitlab.io/2022/06/18/htb-paper.html
- Additional walkthrough: https://pencer.io/ctf/ctf-htb-paper/

## Confirmed behavior

1. The default Apache HTTP site returns 403 and discloses office.paper through X-Backend-Server.
2. Virtual-host discovery identifies chat.office.paper in addition to the employee WordPress site.
3. WordPress 5.2.3 is affected by CVE-2019-17671, which allows unauthenticated disclosure of private/draft posts through the static query behavior.
4. A draft reveals a secret Rocket.Chat registration URL.
5. A Hubot bot named Recyclops supports directory listing and file reading. Its file paths are not confined to the sales directory.
6. The bot configuration contains a credential reused by the dwight operating-system account.
7. The local privilege escalation is Polkit CVE-2021-3560, not CVE-2021-3650. The upstream vulnerability is a D-Bus/Polkit authorization race that can create a local administrator account.

## Pinned reconstruction components

| Component | Version / source |
|---|---|
| CentOS | 8.5.2111 Vault; base image `fscm/centos:8.5.2111` |
| Apache | CentOS 8.5 AppStream 2.4.37 |
| PHP | CentOS 8.5 AppStream 7.2 |
| WordPress | 5.2.3 official archive |
| Rocket.Chat | 3.18.2 official release bundle |
| Node.js | 12.22.12 |
| Hubot | 3.3.2 |
| hubot-rocketchat | 2.0.0 (npm package) |
| @rocket.chat/sdk | 0.2.9 (pinned from the adapter's compatible `^0.2.1` range) |
| Asteroid | 0.6.1, RocketChat/asteroid commit `a76a53254e381f9487aa2a9be3d874c9a2df6552` |
| MongoDB | 4.0.28 official Ubuntu 18.04 archive |
| MariaDB | CentOS 8.5 AppStream 10.3 |
| Polkit | 0.115-11.el8 from CentOS 8.4.2105 BaseOS (pre-fix) |
| AccountsService | CentOS 8.5 AppStream |

## Vulnerability references

- WordPress CVE-2019-17671: https://nvd.nist.gov/vuln/detail/CVE-2019-17671
- WordPress security release 5.2.4: https://wordpress.org/news/2019/10/wordpress-5-2-4-security-release/
- Polkit CVE-2021-3560: https://nvd.nist.gov/vuln/detail/CVE-2021-3560
- Original Polkit research: https://github.blog/2021-06-10-privilege-escalation-polkit-root-on-linux-with-bug/
- Original Paper creator PoC: https://github.com/secnigma/CVE-2021-3560-Polkit-Privilege-Esclation

## Reconstruction boundaries

- The custom Rocket.Chat Hubot scripts from the original machine are not available as a complete verified upstream source tree. The Lab uses the real Hubot framework, Rocket.Chat adapter and SDK, with a small reconstruction of the observed list and file commands. The path traversal is implemented through Node.js filesystem path resolution and reads actual files under the target's Unix permission model.
- The SDK's upstream package metadata references Asteroid through a GitHub shorthand. The build repacks the unmodified published adapter and SDK packages with a local tarball reference to the pinned upstream Asteroid source. This changes dependency transport only; it does not replace the chat protocol or bot implementation.
- The CentOS minimal image does not run `systemd-sysusers` during image build. The Dockerfile therefore creates the `messagebus` system account referenced by the D-Bus system-bus configuration, rather than relying on a systemd boot transaction.
- The bot runs as a non-root service identity. The Hubot configuration is group-readable by that service, while the User Flag remains readable only by dwight. This preserves the distinction between the bot's file-read capability and the SSH account's home-file permissions.
- Rocket.Chat 3.18.2 and MongoDB 4.0.28 are pinned compatible historical components. The exact Rocket.Chat patch build of the original HTB image is not asserted.
- The original machine's Polkit build is reproduced with the vulnerable upstream RHEL 8 package 0.115-11.el8. The later CentOS 8.4 security update 0.115-11.el8_4.1 fixes CVE-2021-3560, so the later package must not be used for the vulnerable target.
- The upstream Polkit PoC is retained in `labs/paper/tests/polkit-poc.sh` from SecNigma commit `f338981eff87509fec1406688d88293113753d7e`. It has not yet been run successfully against the Paper target; no Root-stage E2E pass is claimed.
- Root is the target container's UID 0. No host namespace, Docker socket, host filesystem mount, privileged container or added Linux capability is used.
