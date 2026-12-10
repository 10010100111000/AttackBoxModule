# Paper — Source Research

> Internal research record. Not player-facing material.

## References

- HTB machine: https://www.hackthebox.com/machines/Paper
- Primary walkthrough: https://0xdf.gitlab.io/2022/06/18/htb-paper.html
- Additional walkthrough: https://pencer.io/ctf/ctf-htb-paper/

## Reconstructed attack path

1. The default Apache HTTP virtual host returns 403 and discloses the employee hostname through X-Backend-Server.
2. Virtual-host discovery identifies the employee WordPress site and the Rocket.Chat virtual host.
3. WordPress 5.2.3 is affected by CVE-2019-17671; the static query behavior exposes a private draft containing the chat registration URL.
4. The chat service exposes a secret registration flow. A normal account can discover the Recyclops Hubot integration.
5. Recyclops supports directory listing and file reads. The reconstruction uses real Hubot, the Rocket.Chat adapter and SDK; the custom commands are reconstructed because a complete verified original bot source tree was not located.
6. The file reader resolves paths relative to the sales directory without enforcing a canonical directory boundary. The bot can read its own configuration, whose password is reused by the Dwight OS account.
7. SSH provides the Dwight user foothold and User Flag.
8. The local privilege escalation is Polkit CVE-2021-3560, a D-Bus caller-identity race involving AccountsService.

## Version lock

| Component | Locked version/source |
|---|---|
| OS | CentOS Linux 8.5.2111 |
| Apache | 2.4.37 |
| PHP | 7.2 |
| WordPress | 5.2.3 |
| Rocket.Chat | 3.18.2 |
| Node.js | 12.22.12 |
| Hubot | 3.3.2 |
| CoffeeScript | 1.12.7 |
| hubot-rocketchat | 2.0.0 |
| @rocket.chat/sdk | 0.2.9 |
| Asteroid | 0.6.1, commit a76a53254e381f9487aa2a9be3d874c9a2df6552 |
| MongoDB | 4.0.28 |
| MariaDB | 10.3 |
| Polkit | 0.115-11.el8 (pre-fix build) |

## Vulnerability references

- WordPress CVE-2019-17671: https://nvd.nist.gov/vuln/detail/CVE-2019-17671
- WordPress 5.2.4 security release: https://wordpress.org/news/2019/10/wordpress-5-2-4-security-release/
- Polkit CVE-2021-3560: https://nvd.nist.gov/vuln/detail/CVE-2021-3560
- Polkit research: https://github.blog/2021-06-10-privilege-escalation-polkit-root-on-linux-with-bug/
- Reference PoC repository: https://github.com/secnigma/CVE-2021-3560-Polkit-Privilege-Esclation

## Fidelity and reconstruction notes

- The custom Hubot scripts are a behavior-level reconstruction, not a claim to possess the original source.
- The path traversal is implemented through Node.js filesystem path resolution and actual Unix permissions.
- The bot runs under a non-root service identity. Its own configuration is group-readable; Dwight's User Flag remains private to Dwight.
- The precise original Rocket.Chat patch build is not asserted; 3.18.2 is a pinned compatible historical release.
- Polkit 0.115-11.el8 is deliberately selected. Later CentOS 8.4 security builds include the CVE-2021-3560 fix and are unsuitable for this target.
- Root is container UID 0 only. No privileged container, host mount, Docker socket or extra Linux capability is part of the target.
