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
| Bot | Hubot 3.3.2 / hubot-rocketchat 2.0.0 / @rocket.chat/sdk 0.2.9 / Asteroid 0.6.1 |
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

## Build

From the repository root:

~~~sh
docker build --pull -f labs/paper/Dockerfile -t ttp-paper:local labs/paper
docker run --rm -p 2222:22 -p 8080:80 -p 8443:443 ttp-paper:local
~~~

For a local browser, map office.paper and chat.office.paper to the Docker host address. The target only exposes the mapped ports; Rocket.Chat and database ports remain private.

## Current validation status

- Flag files, release Manifest, Challenge Quiz answers and generated Writeups are included.
- paper-checks.yml validates the Flag/Quiz mapping, generated Writeups, shell syntax and JavaScript syntax.
- paper-smoke.yml builds the target and uses an independent HTTP client to test the default header, WordPress draft disclosure, Rocket.Chat registration and Recyclops directory listing.
- The build pins the published Rocket.Chat adapter and SDK, and uses a pinned Asteroid source tarball instead of Git-over-SSH for the SDK dependency.
- The repository's lab-images.yml workflow also builds changed Lab images and checks startup/health on pull requests.
- The independent player-path E2E for Recyclops file traversal, credential reuse, SSH User Flag and Polkit Root Flag has not yet passed. The Lab must not be marked complete or published until that full-chain E2E is implemented and passes.
