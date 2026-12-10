# Paper

HTB Paper 的单容器 Linux Docker 复现，保留公开入口、WordPress 草稿泄露、Rocket.Chat、Recyclops 文件读取、凭据复用、SSH 与 Polkit 本地提权。

## 服务

| 服务 | 组件 |
|---|---|
| OS | CentOS Linux 8.5.2111 |
| HTTP | Apache 2.4.37 |
| PHP | PHP 7.2 |
| CMS | WordPress 5.2.3 |
| Chat | Rocket.Chat 3.18.2 |
| Bot | Hubot 3.3.2 / CoffeeScript 1.12.7 / hubot-rocketchat 2.0.0 / @rocket.chat/sdk 0.2.9 / Asteroid 0.6.1 |
| MongoDB | 4.0.28 |
| SQL | MariaDB 10.3 |
| SSH | CentOS 8 OpenSSH |
| Local authorization | Polkit 0.115-11.el8 (pre-fix CVE-2021-3560 build) |

## Network surface

- TCP/22: OpenSSH
- TCP/80: default Apache site, office.paper WordPress and chat.office.paper reverse proxy
- TCP/443: default Apache TLS site
- Rocket.Chat binds to 127.0.0.1:48320 only.
- MongoDB and MariaDB bind to loopback / Unix socket only.

The default HTTP vhost returns 403 and discloses the employee-site hostname in X-Backend-Server. The default HTTPS vhost does not add that header. The two application hostnames are Apache virtual hosts.

## Flag boundaries

- User Flag: /home/dwight/user.txt
- Root Flag: /root/root.txt
- Both values are stored in flags/releases/0.1.0.json and copied into the image at build time.
- Root means UID 0 inside the target container. No privileged container, host mount, Docker socket or extra Linux capabilities are used.
- The Recyclops process can read its own Hubot configuration through the path traversal, but Unix permissions prevent it from reading Dwight's User Flag.

## Build

From the repository root:

~~~sh
docker build --pull -f labs/paper/Dockerfile -t ttp-paper:local labs/paper
docker run --rm -p 2222:22 -p 8080:80 -p 8443:443 ttp-paper:local
~~~

For a local browser, map office.paper and chat.office.paper to the Docker host address. The target only exposes the mapped ports; Rocket.Chat and database ports remain private.

## Validation

- Static checks verify the versioned Flag files, Challenge Quiz answers, challenge secrecy and credential-reuse fixture.
- The player-path E2E runs from a fresh target and exercises HTTP discovery, WordPress draft disclosure, Rocket.Chat registration, Recyclops file traversal, the bot's Unix permission boundary, SSH User Flag access, Polkit local authorization, administrator SSH authentication, sudo UID 0 and the exact Root Flag.
- Hubot runs with its pinned CoffeeScript CLI dependency. PolicyKit and AccountsService remain the real CentOS packages; the entrypoint starts their packaged daemons directly because this single-container target does not boot systemd, then checks their D-Bus names.
- Both Challenges start from the target's initial state. The Root Challenge includes the complete path from public services to Root; it does not rely on a previously completed Challenge.
- Challenge directories intentionally contain no writeup.md, per the task-specific content requirement. Public walkthrough references are listed in labs/paper/writeup.md.
- Internal source research, implementation decisions and validation records are kept under reports/paper/.
- The Lab is not considered release-ready until the latest full-chain CI run passes.

## References

- External walkthrough links: labs/paper/writeup.md
- Internal reports: reports/paper/
