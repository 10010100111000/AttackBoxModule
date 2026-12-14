# HTB Cat — 单靶机重建

**状态：完整玩家攻击链 E2E 已通过。** CI 使用一台目标容器，真实执行 Cat 的 Web、SSH、邮件和内部代码审查链；三个 Flag 均与同一份不可变 Release Manifest 一致。

本靶机保留公开可获取的原始 PHP 应用、样式和猫咪图片。原题的私有 Employee Management 仓库没有公开完整源码，因此保留可验证的 README 与 Basic Auth 入口，并将后台页面重建为可操作的员工任务管理原型。

## 攻击链

1. **Web 源码发现：** 网站公开暴露 Git 元数据，可恢复原始 PHP 业务源码。
2. **管理员审核 XSS：** 注册用户名未做 HTML 编码；真实审核浏览器打开原始猫咪详情页时，会在 Owner 字段中渲染该用户名。
3. **SQLite 文件写入：** 管理员接受投稿时，原始业务代码将猫咪名称拼接进 SQLite INSERT。通过真实 SQLite 多语句执行写入 PHP 文件，取得 www-data 命令执行。
4. **数据库凭据：** 从真实 SQLite 用户表恢复 Rosa 的 MD5 密码，并通过 OpenSSH 登录。
5. **日志凭据泄露：** Rosa 属于 adm 组，可读取 Apache 访问日志；Axel 的原始 GET 登录流程将密码写入日志。使用该凭据 SSH 登录并读取 User Flag。
6. **内部项目审核：** Axel 的邮件说明指向仅监听本机的 Gitea 1.22.0。通过本地 sendmail 向 Jobert 提交仓库链接，真实 Chromium 审核机器人打开仓库并点击描述链接，触发 CVE-2024-6886。
7. **Root：** XSS 在 Gitea 管理员会话中读取私有 Employee Management 仓库的 index.php，恢复 Basic Auth 密码；该密码同时可用于 Linux root。

## 网络与访问

- 对外只暴露 HTTP/80 和 SSH/22。
- 公开 HTTP 入口：`http://<靶机IP>:80/`，Apache 只有一个站点虚拟主机，直接 IP 访问即可；`cat.trytopwn.test` 可作为可选别名映射到靶机 IP，但不是初始访问前提。
- Gitea 仅监听 `127.0.0.1:3000`，通过 SSH 本地端口转发访问。
- Postfix SMTP 仅监听 `127.0.0.1:25`。玩家通过 Axel 的本地 `sendmail` 提交邮件，不需要暴露 SMTP 端口。

## 真实性与实现边界

- 原始公开 Cat PHP 页面、CSS、图片、SQLite 路径、用户记录和业务路由均保留。
- Gitea 使用上游 1.22.0 二进制，真实运行 CVE-2024-6886；没有模拟 Git 服务或伪造漏洞接口。
- 猫咪审核与邮件仓库审核由同一个真实 Chromium 进程完成。
- 私有 Employee Management 仓库的 README 和 Basic Auth index.php 按公开 writeup 证据重建；dashboard.php、logout.php、style.css 是明确标注的功能性重建，不声称与原私有源码逐字节一致。
- Chart.js 2.9.4 使用上游发行文件，MIT License 已保留，见 `THIRD-PARTY-NOTICES.md`。
- 只有目标镜像会发布。CI 攻击端仅在测试期间创建，完成后删除，不会生成第二个靶机镜像。

## 自动化验收

专用 `.github/workflows/cat-lab.yml` 会：

- 生成三个不同的版本化 Flag，并同步目标种子和三个 Challenge 的答案。
- 构建并启动且只启动一个 Cat 目标容器。
- 验证原始 PHP 业务路由、Git 元数据、真实 Gitea 版本、私有仓库、本机 SMTP、SSH、SQLite、Flag 权限和资源占用。
- 使用临时攻击端从注册、投稿、管理员 XSS、SQLite 文件写入、Rosa/Axel SSH、Apache 日志、sendmail、Gitea 存储型 XSS 一直走到 root。
- 比对 Web/User/Root 三个 Flag 与本次 Release Manifest，最后清理目标、网络和临时攻击端。

最近一次完整 E2E：通过。目标镜像约 352 MB；单容器 smoke 测试的内存占用约 240 MiB（1 GiB 限额）。

## Desktop frontend acceptance

The Lab CI starts a temporary non-root Chromium container on the target's isolated Docker network, using a fixed **1440×1000 desktop viewport**. Mobile viewport/device testing is intentionally out of scope. Acceptance covers:

- Home, Vote, Winners, Join, Contest, Admin and Cat Details pages and navigation.
- Local CSS and cat image delivery.
- Closed-voting state and disabled Vote controls.
- Registration, duplicate-registration errors, registration/login toggle, invalid login and valid login.
- Real contest image uploads by an authenticated member, with the persisted submissions visible in the administrator queue.
- Administrator detail view, accept/reject actions, empty-queue state and access-control redirects.

Screenshots are retained as the `cat-desktop-browser-evidence` CI artifact. The full browser acceptance, Gitea/SMTP service checks and Web → SSH → Root attack chain all passed in the same CI run.

## 本地构建

~~~sh
docker build -t ttp-cat:local -f labs/cat/Dockerfile labs/cat
docker run -d --name cat-local \
  -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 \
  ttp-cat:local
docker inspect -f '{{.State.Health.Status}}' cat-local
~~~
