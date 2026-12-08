# Facts — Camaleon CMS / MinIO / Facter Lab

**状态：** Facts 1.1.0 已交付三枚独立 Flag 与七道阶段问答。CMS Admin Flag 是 Camaleon 受保护文件系统设置中真实的 MinIO S3 Secret Key。独立玩家完整 Web → CMS Admin → MinIO → SSH User → Facter Root 路径在同步最新 main 后通过（[post-sync E2E run 47979338121](https://github.com/10010100111000/AttackBoxModule/actions/runs/47979338121)）。PR #255 当前可合并但仍未合并；GHCR 未发布。

**上游参考：** [HTB Facts](https://www.hackthebox.com/machines/facts) · [0xdf Facts writeup](https://0xdf.gitlab.io/2026/06/06/htb-facts.html) · [Camaleon CMS 2.9.0](https://github.com/owen2345/camaleon-cms/tree/2.9.0)

## 实现与来源

本 Lab 将多个真实组件放在同一个 Linux Docker 容器内，保留目标链需要的服务与权限边界。它不是原始主机镜像或逐字节复制；应用初始化、容器编排和必要的兼容处理为本仓库重建。

| 层 | 固定组件 | 来源 / 说明 |
|---|---|---|
| CMS | Camaleon CMS 2.9.0 | 上游 commit `c3292fef7a84543a65584cab654a39b25bc7f523`，MIT |
| Web runtime | Ruby 3.3.7、Rails 8.0.1 | 目标兼容栈；依赖锁定在构建生成的 Bundler 环境 |
| Web server | Nginx 1.26.3 | 官方 `nginx:1.26.3-bookworm` 镜像 |
| Object storage | MinIO RELEASE.2025-09-07T16-13-09Z | 官方发布二进制及 SHA-256 sidecar，AGPL-3.0 |
| Storage client | MinIO Client RELEASE.2025-08-13T08-35-41Z | 官方发布二进制及 SHA-256 sidecar，AGPL-3.0 |
| SSH | OpenSSH 9.9p1 | 官方源码包，构建时校验 SHA-256 |
| Privilege tool | Facter 4.10.0 | RubyGems / Puppet 官方版本，Apache-2.0；安装在 RubyGems 系统默认目录，确保 sudo 环境重置后仍可加载 |

许可证文本和上游来源见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 `licenses/`。准确版本、提交和证据见 [source-lock.json](source-lock.json)。

## 服务与端口

- TCP 80：Nginx 入口，反向代理 Camaleon CMS，并代理公开媒体路径 `/randomfacts/` 到 MinIO S3 API。
- TCP 22：OpenSSH，仅允许 `trivia` 公钥登录；禁用密码认证与 root 登录。
- TCP 54321：MinIO S3 API。
- MinIO Console 9001 只绑定容器回环地址，不作为外部服务端口。
- Rails/Puma 仅监听 `127.0.0.1:3000`。

容器内的 MinIO 数据目录、SQLite 数据库和 CMS 初始化均在启动时准备。该容器是教学靶机，不可用于生产部署；镜像内存在刻意保留的弱凭据、漏洞和 sudo 授权。

## 玩家路径与权限边界

1. 正常注册并登录 Camaleon CMS。
2. 利用 Camaleon CMS 2.9.0 密码更新流程中的 Mass Assignment 缺陷，越权修改当前用户的 `role` 属性，获得站点管理员权限（CVE-2025-2304）。
3. 在受保护的站点文件系统设置中读取真实的 MinIO S3 Secret Key；该值同时作为 CMS Admin Flag 提交。
4. 使用同一凭据访问 MinIO，枚举 `internal` 与 `randomfacts` Bucket；从 `internal` 取得加密的 Ed25519 私钥。
5. 对私钥进行格式转换与离线口令审计，恢复口令后以 `trivia` 身份 SSH 登录。
6. `trivia` 可读取权限设置为 `root:william 0644` 的 `/home/william/user.txt`，但并不是 `william` 账户。
7. `trivia` 被允许免密执行 `/usr/bin/facter`。Facter 会加载用户可控的 Ruby custom facts；利用其 root 执行上下文读取 Root Flag。

备用的 CVE-2026-1776 S3 上传路径与旧版本 CVE-2024-46987 不属于本 Lab 的主要路线，不应与主路线混写。

## 玩家可见功能与路径验收

| 入口 | 预期正常行为 | 当前验证证据 |
|---|---|---|
| `GET /` | 展示 Facts 内容首页 | 独立攻击者 E2E 断言首页内容 |
| `GET /randomfacts/logo.svg` | 从公开媒体 Bucket 读取静态资源 | 独立攻击者 E2E 检查响应与 SVG 内容 |
| `GET/POST /admin/register` | 注册普通用户 | E2E 通过真实表单和 CSRF token 注册 |
| `GET/POST /admin/login` | 建立用户会话 | E2E 通过真实登录表单验证会话 |
| `GET /admin/profile/edit` | 显示个人资料与密码更新表单 | E2E 检查真实表单及 `updated_ajax` 路由 |
| `POST /admin/users/:id/updated_ajax` | 更新账户资料 | E2E 通过该真实路由测试角色参数处理 |
| `GET /admin/dashboard` | 管理员仪表板 | E2E 在权限提升后检查管理员会话 |
| `GET /admin/settings/site?tab=filesystem` | 查看站点文件存储设置 | E2E 验证管理员读取的 Secret Key 与 CMS Admin Flag 一致，并验证普通用户被拒绝 |
| `TCP/22` | trivia 公钥认证 | 独立攻击者 E2E 使用恢复的私钥连接 |
| `TCP/54321` | MinIO S3 API | 独立攻击者 E2E 使用 CMS 设置凭据访问 |

表中的业务流程由 `.github/workflows/facts-e2e.yml` 的独立攻击者测试覆盖。首页、媒体、注册、登录、个人资料、管理后台、文件系统设置属于已纳入自动化检查的路径；更广泛的 CMS 编辑器、内容发布、主题、插件管理等功能没有在本 Lab 中宣称完成浏览器验收。

## Flag 与 Challenge

Facts 当前唯一支持的不可变 Flag 发布版本为 1.1.0，包含 CMS Admin、User、Root 三枚独立 Flag。CMS Admin Flag 是真实的 `filesystem_s3_secret_key`，也就是 MinIO `facts-cms` 用户的 S3 Secret Key；User 与 Root Flag 分别位于 `/home/william/user.txt` 和 `/root/root.txt`。启动时不生成或轮换 Flag。

| Flag | 实际位置 / 作用 | 对应 Challenge |
|---|---|---|
| CMS Admin | Camaleon 文件系统设置中的真实 MinIO S3 Secret Key | ReadingRoom、AccountReview、QuietLedger |
| User | `/home/william/user.txt` | AccountReview、QuietLedger |
| Root | `/root/root.txt` | QuietLedger |

- [ReadingRoom](../../challenges/facts-cms/ReadingRoom.md)：Web Security，仅覆盖 CMS 管理阶段 Flag。
- [AccountReview](../../challenges/facts-web/AccountReview.md)：Linux Fundamentals，复用 CMS Admin Flag 并继续验证主机普通用户阶段。
- [QuietLedger](../../challenges/facts-linux/QuietLedger.md)：Linux Privilege Escalation，复用前置 Flag 并完成 Root 阶段。

Lab 技术题解母稿位于 [`writeup.md`](writeup.md)；三道 Challenge 的官方题解由 `scripts/sync_challenge_writeups.py` 从母稿按阶段映射生成。

## 构建与验收

```sh
docker build -t ttp-facts:local -f labs/facts/Dockerfile labs/facts
docker run --rm --name facts-local -p 8080:80 -p 2222:22 -p 54321:54321 ttp-facts:local
```

PR 工程 CI 检查固定 Flag 与全部 Quiz 答案、Python/Shell/JSON 静态校验、Lab 母稿到 Challenge Writeup 的派生一致性、目标与独立攻击者镜像构建、隔离网络启动、健康检查、关键服务版本、Flag 文件属主/权限，以及独立攻击者从 CMS Admin S3 凭据到 User/Root 的完整路径。容器内文件检查属于工程初始化验收；独立攻击者 E2E 才是玩家侧链路测试。

1.1.0 三 Flag post-main-sync 全链验收：[Facts 1.1.0 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47979338121)。最新 PR-head 独立攻击者全链验收：[Facts PR E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47980364281)。三 Flag / 七问答及构建检查见 [PR #255 最新 Checks](https://github.com/10010100111000/AttackBoxModule/pull/255)。

`lab/htb-facts` 已将 main 的最新 9 个提交合并进来，合并提交为 `3bf7cae5c2e063a4d013d86974d00449a2a3a4c0`；同步后的完整攻击链 E2E 与题解一致性检查均通过。
