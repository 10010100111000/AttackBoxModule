# HTB Strutted — 单机靶机选型与制作计划

**状态：** 已通过 PR #213 合并 main 并发布 GHCR；三阶段分段 CI、题解母稿、Challenge 派生题解和目录校验均通过。
**来源：** [HTB Strutted](https://www.hackthebox.com/machines/strutted) · [0xdf — HTB Strutted](https://0xdf.gitlab.io/2025/01/28/htb-strutted.html)
**目标：** 一台 Ubuntu 22.04 Linux Docker 靶机；Nginx 对外提供 HTTP，反向代理到真实 Apache Tomcat / Apache Struts 应用，另提供 OpenSSH。只对玩家暴露 TCP/22 和 TCP/80。

## 1. 选题理由

Strutted 补充当前靶机组合中缺少的 Java Web / Apache Struts 文件上传方向。它把真实 CVE-2024-53677、Java Web 应用的文件上传处理、Tomcat 部署配置、SSH 凭据复用，以及 tcpdump 特权调用串成一台中等难度 Linux 机器。

- Apache Struts、Tomcat、Nginx、OpenSSH、tcpdump 均为开源软件；本 Lab 不依赖商业应用再分发许可。
- HTB 官方页面和公开复盘提供可核实的机器行为、依赖版本及阶段证据。
- 仓库原先没有 Strutted Lab；本实现使用独立编写的应用业务代码，不声称复制或再分发 HTB 原始自定义源码。
- 与现有 Zipping 的 ZIP/symlink 路径不同，Strutted 的 Web 入口是 Apache Struts FileUploadInterceptor 的参数绑定与路径遍历。

## 2. 原题证据与固定版本

| 组件 | 固定版本 | 用途 |
|---|---|---|
| Ubuntu | 22.04 | 单容器基础系统 |
| Nginx | 1.18.0-6ubuntu14.24 | 公网 HTTP 入口、反向代理 |
| OpenSSH | 1:8.9p1-3ubuntu0.18 | james SSH 登录 |
| OpenJDK | 17.0.21.1+2-1~22.04.1 | WAR 运行 |
| Tomcat | 9.0.58-1ubuntu0.2 | Servlet/JSP 容器 |
| Apache Struts | 6.3.0.1 | 真实 CVE-2024-53677 受影响组件 |
| tcpdump | 4.99.1-3ubuntu0.2 | james 的 sudo 提权工具 |

Apache 官方公告 S2-067 说明 Struts 6.0.0 至 6.3.0.2 受影响，前提是应用使用旧的 `FileUploadInterceptor`；修复要求升级到 6.4.0 或更高版本并迁移至新的 `ActionFileUploadInterceptor`。本 Lab 固定 Struts 6.3.0.1，并使用真实旧拦截器。

参考：
- Apache 官方公告：<https://cwiki.apache.org/confluence/display/WW/S2-067>
- NVD：<https://nvd.nist.gov/vuln/detail/CVE-2024-53677>
- Maven 元数据：<https://central.sonatype.com/artifact/org.apache.struts/struts2-core/6.3.0.1>

## 3. 目标架构

单一 Linux Docker target：
- TCP/80：Nginx 反向代理到 loopback Tomcat 9.0；
- Tomcat：运行真实 Struts 6.3.0.1 WAR、JSP 和 SQLite；
- TCP/22：OpenSSH；
- `tomcat`：Web 应用身份，可读应用数据库和 Tomcat 配置；
- `james`：SSH 普通用户，可读 User Flag，可 sudo 执行真实 tcpdump；
- `root`：系统管理员；
- 仅暴露 TCP/22、TCP/80；Tomcat 8080 只监听 loopback。

不运行额外靶机容器，不使用 Docker socket、特权容器或容器逃逸。Tomcat 进程设置 `no_new_privs`，避免 Web RCE 直接通过 SUID 程序越过应用服务账户边界。

## 4. 三个 Flag 阶段与两道 Challenge

一台 Lab、一份镜像、两道 Challenge、三枚独立 Flag：

1. **Web 服务账户 Flag（TryToPwn 增加的考核阶段）**
   - 正常使用图片上传业务，理解 multipart 文件上传；
   - 利用真实 Apache Struts 旧 FileUploadInterceptor 触发 CVE-2024-53677；
   - 取得 Tomcat 服务账户执行能力；
   - 从 SQLite `APP_CONFIG.web_flag` 读取 Web Flag。该表与分享链接映射同属真实应用数据库，数据库目录只允许 Tomcat 访问。
2. **James User Flag**
   - 检查真实 Tomcat 配置；
   - 发现可复用的 SSH 凭据；
   - 通过 OpenSSH 登录 james，取得 User Flag。
3. **Root Flag**
   - 从 james 的 SSH 立足点审计 sudo；
   - 利用 tcpdump 日志轮转后的 `-z` helper 与 `-Z root` 执行边界取得 Root Flag。

Challenge 绑定：
- `strutted-web`（Web Security）：Web + User 两枚 Flag；
- `strutted-linux`（Linux Privilege Escalation）：复用 User Flag，再提交 Root Flag。

原题 HTB 的主要目标是 User / Root；Web Flag 是 TryToPwn 为了让 Web 立足点本身有独立考核价值而增加的阶段，不冒称为原题目标。

题面不得泄露 CVE 编号、上传参数、Tomcat 配置路径、凭据或提权参数。

## 5. 正常业务

图片托管服务必须真实实现：
- 首页、导航、About/How 页面；
- 普通 JPEG/PNG/GIF 上传及 MIME / magic-byte / 大小校验；
- 文件写入、SQLite 映射记录、短链接生成；
- 分享页面真实显示图片，原始图片 URL 可直接访问；
- 下载真实构建生成的 Maven 项目 ZIP；
- 无效图片有明确反馈，未知分享链接返回 404；
- Copy Shareable Link 在 HTTP 环境有可用 fallback。

不能用空页面、HTTP 200 假路由或只存在于题面中的按钮代替业务实现。

## 6. 许可证与源码边界

- 原题可下载的 `strutted.zip` 被公开复盘提及，但本 Lab 不复制或再分发其自定义应用源码。
- TryToPwn 独立实现普通图片托管业务；Struts、Tomcat、Nginx、OpenSSH、tcpdump、SQLite 均使用真实上游组件。
- Apache Struts 6.3.0.1 和旧 `FileUploadInterceptor` 是 CVE 的实际触发条件；不使用模拟 API 或自制漏洞处理器。
- Tomcat 配置中的凭据复用关系保留，james 的 SSH 密码与原题公开证据一致。
- 版本与许可证记录在 `labs/strutted/source-lock.json` 和 `LICENSE-NOTICES.md`。

## 7. Flag 与镜像

- `web`：首次初始化时从构建阶段注入的受保护 seed 写入 SQLite `APP_CONFIG.web_flag`，随后删除 seed；运行时不生成 Flag。
- `user`：固定写入 `/home/james/user.txt`，`james:james 0600`。
- `root`：固定写入 `/root/root.txt`，`root:root 0600`。
- 同一版本 manifest 同步所有 Flag seed 和 Challenge Quiz 答案；main 镜像构建只消费已验证的版本数据，不重新生成或检查 Flag。
- 多阶段 Dockerfile：Maven builder 与 Ubuntu runtime 分离；Tomcat 8080 不发布；只安装实际运行依赖。

## 8. 验收

PR CI 负责：
- 验证 immutable manifest、Flag seeds 和 Challenge Quiz 答案一致；
- 构建并启动单一目标容器；
- 检查 Nginx/Tomcat/SSH 健康、公开端口和正常业务路径；
- 使用真实 Struts 6.3.0.1 上传流程执行无害 JSP；JSP 通过 JDBC 查询 SQLite `APP_CONFIG.web_flag`，并与 Manifest 精确比较；
- 检查 User/Root Flag 的实际值和权限边界；
- 检查 Tomcat `no_new_privs` 与 james 的 sudo tcpdump 命令；
- 检查重启恢复并输出镜像体积、内存、PID 和依赖版本。

完整玩家侧 tcpdump Root 利用链作为额外人工验证，不把它强行变成所有靶机的统一 CI 合并门禁。未执行的验证不得标记为 PASS。Worker 部署不属于本流程。


## 9. 当前验证结果

**CI #47365660283：PASS** — [GitHub Actions run](https://github.com/10010100111000/AttackBoxModule/actions/runs/47362681499)

- 三枚 Flag 的 Manifest、构建 seed 和 Challenge Quiz 答案一致。
- 镜像构建、单容器启动、健康检查、HTTP/SSH 端口检查通过。
- 普通图片上传、SQLite 分享映射、分享页面、直接图片 URL、无效图片拒绝、未知链接 404、项目 ZIP 下载通过。
- Struts 6.3.0.1 真实 legacy FileUploadInterceptor 上传探针通过，JSP 实际以 tomcat 身份执行。
- SQLite Web Flag 值与 Manifest 完全一致；james 无法读取 Web 数据库。
- OpenSSH 密码登录 james 成功，实际返回 User Flag，并与 Manifest 一致。
- Tomcat、james、root 三个权限边界和 Flag 文件权限检查通过；Tomcat 的 NoNewPrivs 为 1。
- tcpdump post-rotation helper 由 james 通过 sudo 调用，实测 helper 的有效 UID 为 0，并确认 Root Flag 路径对该 helper 可读。
- 容器重启与健康恢复通过。

实测镜像 **192,968,109 bytes**，重启后内存 **168.3 MiB**，PID **49**。组件版本固定在 Dockerfile 和 source-lock 中。

**验证边界：** 以上是分阶段、针对性验证，不是一次从公开 Web 入口开始、自动从 RCE 中提取凭据、再 SSH 并提权到 Root 的连续玩家 E2E。不能将其写成完整攻击链 E2E 已通过。


## 10. Main 合并与镜像发布

- PR：[#213](https://github.com/10010100111000/AttackBoxModule/pull/213)，已合并。
- Main commit：`3a48bd43a351e7fb0864c9ba557d3bd86cd0d603`。
- PR 阶段完整靶机验收：[#47365660283](https://github.com/10010100111000/AttackBoxModule/actions/runs/47365660283)，通过。
- GHCR 发布：[#47366366140](https://github.com/10010100111000/AttackBoxModule/actions/runs/47366366140)，通过。
- Latest tag：`ghcr.io/10010100111000/attackbox-labs:strutted-latest`。
- Immutable tag：`ghcr.io/10010100111000/attackbox-labs:strutted-sha-3a48bd43a351`。
- Digest：`sha256:a43e3c073ab3c51f544a16e183c97c0490c6687ba49eaf42a209841f090c0a60`。

主分支发布工作流完成镜像构建和 GHCR 推送；该工作流中的独立启动/健康步骤为 skipped。PR 专项验收已独立通过容器启动、健康、业务、重启和三阶段检查，不将发布工作流的 skipped 说成健康检查通过。
