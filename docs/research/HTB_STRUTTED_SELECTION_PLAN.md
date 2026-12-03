# HTB Strutted — 单机靶机选型与制作计划

**状态：** 已选题，进入实现；开发分支 `lab/htb-strutted`。
**来源：** [HTB Strutted](https://www.hackthebox.com/machines/strutted) · [0xdf — HTB Strutted](https://0xdf.gitlab.io/2025/01/28/htb-strutted.html)
**目标：** 一台 Ubuntu 22.04 Linux Docker 靶机；Nginx 对外提供 HTTP，反向代理到真实 Apache Tomcat / Apache Struts 应用，另提供 OpenSSH。只对玩家暴露 TCP/22 和 TCP/80。

## 1. 选题理由

Strutted 补充当前靶机组合中缺少的 Java Web / Apache Struts 文件上传方向。它把真实 CVE-2024-53677、Java Web 应用的文件上传处理、Tomcat 部署配置、SSH 凭据复用，以及 tcpdump 特权调用串成一台中等难度 Linux 机器。

选择它替代 Bamboo 的原因：
- 主要组件 Apache Struts、Tomcat、Nginx、OpenSSH、tcpdump 均为开源软件，可按各自许可证构建和发布，不依赖商业应用再分发许可。
- HTB 官方页面和 0xdf 复盘均有可核实的机器行为、依赖版本及阶段证据。
- 仓库当前没有 `labs/strutted`、对应 Challenge、同名开发分支或 PR；本次不会重复制作已有 Lab。
- 与现有 Zipping 的 ZIP/symlink 路径不同，Strutted 的 Web 入口是 Apache Struts FileUploadInterceptor 的参数绑定与路径遍历。

## 2. 原题证据与版本边界

| 组件 / 行为 | 原题证据 | 复现决策 |
|---|---|---|
| OS | Ubuntu 22.04 系列；OpenSSH 8.9p1 Ubuntu | 采用 Ubuntu 22.04 基底；记录实际包版本与原题差异 |
| Nginx | 1.18.0 Ubuntu | 采用 Ubuntu 22.04 对应包；HTTP 80 反代至 Tomcat |
| Java | 原题构建镜像使用 OpenJDK 17 | 使用固定 JDK 17 构建 WAR；运行时固定兼容 JRE |
| Tomcat | 原题 Dockerfile 使用 Tomcat 9.0 系列 | 固定一个 Tomcat 9.0.x 版本并记录实际版本 |
| Apache Struts | 原题 Maven POM 的 `struts2.version` 为 6.3.0.1 | 固定 `struts2-core:6.3.0.1`；保留旧 `FileUploadInterceptor`，不得迁移到修复后的 Action File Upload 机制 |
| OpenSSH | 22/tcp | 容器内真实 sshd；james 账户可通过 SSH 登录 |
| tcpdump | james 可无密码 sudo 执行 `/usr/sbin/tcpdump` | 安装真实 tcpdump，保留 sudo 权限和可触发的 post-rotation helper 机制 |

### CVE-2024-53677 真实性

Apache 官方公告 S2-067 说明：Struts 6.0.0 至 6.3.0.2 受影响，前提是应用使用旧的 `FileUploadInterceptor`；修复要求至少升级到 6.4.0 并迁移到新的 `ActionFileUploadInterceptor`。本 Lab 固定 Struts 6.3.0.1，并实际使用旧拦截器。不能用自制参数判断器、伪造上传成功或硬编码文件写入来模拟该 CVE。

参考：
- Apache 官方公告：<https://cwiki.apache.org/confluence/display/WW/S2-067>
- NVD：<https://nvd.nist.gov/vuln/detail/CVE-2024-53677>
- Apache Struts 6.3.0.1 Maven 元数据：<https://central.sonatype.com/artifact/org.apache.struts/struts2-core/6.3.0.1>

## 3. 目标架构

单一 Linux Docker target：
- TCP/80：Nginx 1.18，提供 image-hosting 网站并反向代理到 Tomcat；
- loopback / container-local：Tomcat 9.0，运行 Struts 6.3.0.1 WAR；
- TCP/22：OpenSSH；
- SQLite：保存上传文件映射/图片记录等真实应用数据；
- `james`：SSH 用户，具备原题 sudo tcpdump 规则；
- `tomcat`：Tomcat 服务身份，不能直接访问 james 的 home 或 User Flag；
- root：仅通过真实 sudo tcpdump post-rotation 执行边界取得。

不运行额外目标容器，不使用宿主机攻击、Docker socket、特权容器或容器逃逸。容器需要默认 Docker 网络能力中 tcpdump 所需的最小能力；不得为了让提权工作而设置 `--privileged`。

## 4. 预期学习阶段与 Challenge

一台 Lab，两道渐进式 Challenge，共用同一镜像：

1. **Web Security — Strutted Image Upload**
   - 从正常图片托管站点探索，理解 multipart 上传和服务器端文件处理；
   - 通过真实 Apache Struts 旧 FileUploadInterceptor 机制复现 CVE-2024-53677；
   - 获得 tomcat 身份后，分析 Tomcat 配置与应用部署文件，发现可复用的 james SSH 凭据；
   - 通过 OpenSSH 登录 james，取得 User Flag。

2. **Linux Privilege Escalation — Strutted Packet Capture**
   - 从 james 的 SSH 立足点开始；
   - 枚举 sudo 权限和 tcpdump 的日志轮转后处理机制；
   - 通过真实 tcpdump 的 `-z` helper 与 `-Z root` 执行边界取得 Root Flag；
   - 复用 Web Challenge 的 User Flag，不新增重复 Flag。

题面不得泄露 CVE 编号、上传参数、Tomcat 配置路径、凭据或提权参数。

## 5. 正常业务范围（先完成再出题）

站点是图片托管/分享服务，至少实现：
- 首页、导航、About/How 页面；
- 上传普通图片并校验图片类型/大小；
- 将图片文件真实写入上传目录并在数据库记录映射；
- 图片列表或详情页显示真实上传内容；
- 为每张图片生成可访问分享 URL；
- 下载原题公开提供的配置归档（若可合法获取）；若无法取得原文件，提供说明文档而非虚构原版源码；
- 真实错误反馈、无效图片拒绝、资源不存在时正确 404；
- 不保留误导性的无效按钮。原题 Copy 按钮有 secure-origin 限制，重建时可修复为正常可用的复制功能，并在 README 记录偏差。

必须从浏览器可见入口核查路由、上传、查看、复制/分享和错误响应；不能只以 HTTP 200 作为普通业务通过。

## 6. 源码复用与重建边界

- 原题公开资料确认存在一个可下载的 Strutted Docker 配置包，包含 Maven 项目、Tomcat 配置及 `tomcat-users.xml`。实现前优先核实该原始包是否可由授权公开入口取得。
- 若不能直接取得，按公开观察重建普通图片托管业务和 Struts Action；记录自编代码与原题不可确认部分。
- Struts、Tomcat、Nginx、OpenSSH、tcpdump 必须是真实上游组件和固定版本；CVE 仅由真实受影响 Struts 依赖及旧拦截器触发。
- `tomcat-users.xml` 中的凭据复用关系和 james SSH 身份必须按公开证据保留；不得设置 SSH 测试后门或另造认证 API。
- sudoers 中的 tcpdump 规则、二进制路径、实际执行用户及抓包权限都必须在运行容器中核验。

## 7. 镜像与资源

- Ubuntu 22.04 slim/minimal 基底；
- Maven builder 与运行时分离，多阶段构建；
- 固定 Maven 依赖版本、Tomcat 版本和 apt 包版本；
- 构建阶段只保留 WAR、运行 JRE、Nginx、OpenSSH、tcpdump、sudo、SQLite 运行库及必要诊断组件；
- 只暴露 TCP/22 和 TCP/80；Tomcat 8080 不发布到宿主；
- 健康检查检查 Nginx、Tomcat 应用路由和 sshd；
- CI 输出镜像字节数、启动时间、重启后内存和 PID 数据；
- 不在镜像中安装攻击工具或独立测试客户端。

## 8. 验收门

按 `docs/LAB_PRODUCTION_PLAYBOOK.md` 执行 G1–G6：
- G1：固定来源、许可证、依赖和受影响版本；
- G2：完成正常图片托管业务与浏览器/HTTP 路由验收；
- G3：实现真实 Struts 上传漏洞、SSH 用户边界和 tcpdump sudo 权限；按 PR 阶段固定 Manifest 与 Flag；
- G4：PR CI 构建镜像、启动容器、检查 health/端口/关键业务路径、Flag 初始化数据与 Challenge 答案一致；
- G5：根据实测业务与阶段定稿 Challenge 和唯一 Lab Writeup 母稿；
- G6：生成 Challenge Writeup、更新 catalog 与报告、完成 PR 最终提交检查。

完整玩家侧攻击链 E2E 作为补充验证，不强制变成所有靶机的 CI 合并门禁。未执行的验证不得写成 PASS。main 镜像发布只消费 PR 已验收的 Flag 和 Challenge，不重新生成或检查 Flag。Worker 部署不属于本流程。
