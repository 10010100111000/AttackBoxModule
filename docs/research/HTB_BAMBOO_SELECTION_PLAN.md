# HTB Bamboo — 暂停：PaperCut 授权阻塞

**状态：** 选题研究已完成，但暂停实现；不得构建或发布含 PaperCut NG 二进制的 TryToPwn 镜像，除非取得 PaperCut 明确书面授权。
**原因：** PaperCut 当前 EULA 对第三方服务、向第三方披露软件及转让/再许可有明确限制（第 4.5 条）。TryToPwn 的在线靶场服务和公开 GHCR 镜像可能落入这些限制。此处不是法律意见；在取得厂商书面许可或律师确认前，不把“可下载试用版”视为允许公开托管和再分发。
**保留内容：** 原选题研究和真实漏洞机制仍有参考价值。后续若取得书面授权，可从本分支恢复研究；否则不继续制作。
**替代选题：** 当前转向 HTB Strutted，使用 Apache Struts、Tomcat、Nginx、OpenSSH、tcpdump 等开源组件。

---

**状态：** 已选题，开始制作；开发分支 `lab/htb-bamboo`。本 Lab 独立于正在制作的 HackNet，不修改 HackNet 或 Artificial。
**来源：** [HTB Bamboo](https://www.hackthebox.com/machines/bamboo) · [0xdf — HTB Bamboo](https://0xdf.gitlab.io/2026/02/03/htb-bamboo.html)
**目标：** 一台 Linux Docker 靶机；对玩家暴露 SSH 与 Squid Proxy，PaperCut NG 仅通过代理访问，内部应用不直接发布。

## 1. 选题理由

Bamboo 补充 HackNet 不覆盖的网络代理与内网服务发现知识：Squid HTTP proxy、通过代理枚举 loopback 内部端口、PaperCut NG 管理业务、真实身份验证绕过、应用内脚本执行，以及 Linux PATH/特权任务配置错误。与当前已有 Django/Pickle、SSTI、数据库备份类靶机形成不同的学习路径。

## 2. 参考证据与真实性边界

- HTB 官方简介确认该机为 Medium Linux，入口为 Squid proxy，代理后可发现 PaperCut NG，利用 CVE-2023-27350 获取 foothold，最后利用 root 执行脚本的错误配置提权。
- 0xdf 公开复盘记录了 Squid 代理入口、PaperCut NG 22.0.5 Build 63914、SetupCompleted 认证绕过、Print Scripting 功能及 papercut 用户立足点。
- FBI/CISA 联合公告确认 CVE-2023-27350 是 PaperCut NG/MF 的真实访问控制缺陷：受影响版本在 SetupCompleted 流程存在认证绕过；取得管理员访问后可滥用产品既有功能实现代码执行。
- 不能将通用 Java/Rhino 假接口或硬编码响应称为 PaperCut 漏洞。必须使用真实受影响 PaperCut NG 版本及真实 Web 管理流程。若原始安装包/历史依赖无法合法可靠取得，先记录阻碍，不以自制模拟器冒充。
- PaperCut 安装包许可、下载可用性、目标架构兼容性及其运行依赖需在 G1 阶段核实；许可证与来源说明写入 Lab 文档。

## 3. 目标服务布局

单一 Linux Docker target：
- TCP/22：OpenSSH；
- TCP/3128：Squid，允许玩家从代理访问目标自身的 loopback 内部 PaperCut Web 服务；
- PaperCut NG Web 服务只绑定 loopback（参考端口 9191），不得直接暴露给玩家；
- 不启动额外目标容器、不使用容器逃逸或宿主机攻击。

## 4. 预期学习阶段（待证据与实现验证）

1. **Network Services / Web Security：** 识别 Squid HTTP proxy，理解 HTTP 代理与 CONNECT/普通 HTTP 请求差异；通过代理枚举内部服务，发现 PaperCut NG。
2. **Web Security：** 在真实 PaperCut NG 受影响版本中验证 CVE-2023-27350 SetupCompleted 认证绕过；通过产品原生打印脚本管理流程形成 papercut 用户立足点。
3. **Linux Privilege Escalation：** 枚举进程、PATH、脚本调用关系与目录权限，复现原题 root 特权任务的真实错误配置，取得 Root Flag。

最终 Flag 数量与 Challenge 拆分依据真实阶段与 TryToPwn 教学价值确定，不预先强制增加 Web Flag 或中间 Flag。

## 5. 普通业务要求

PaperCut 页面需呈现真实产品的正常登录/管理与打印管理业务，不只保留 SetupCompleted 漏洞入口。检查玩家可见页面、静态资源、会话、打印机/脚本配置流程及错误响应。Squid 应按真实代理行为工作，不能用自制端点模拟代理转发。

## 6. G1 阶段待完成

- 锁定可复现的 PaperCut NG 22.0.5 Build 63914 安装来源、哈希、许可和依赖。
- 确认 Debian/Ubuntu 运行基底及 Java 运行时要求。
- 确认原题 root 脚本调用链、PATH 搜索规则、目录所有权与触发动作；只按公开证据重建，不补造 cron 或假 SUID 路径。
- 确认 Squid 版本/配置与内部 PaperCut 服务的网络边界。
- 建立 source-lock、Docker 多阶段构建/安装方案和资源预算。

## 7. 验收

按仓库 `docs/LAB_PRODUCTION_PLAYBOOK.md` 执行 G1–G6：先完整正常业务，再真实漏洞与 Flag；PR 阶段同步版本 Manifest、初始化数据与 Challenge 答案；CI 验证构建、启动、健康、端口、业务关键路径与 Flag 写入一致性。完整玩家侧攻击链只在实际执行后如实记录。main 镜像流程仅构建并发布，不再生成/检查 Flag。Worker 部署不属于本任务。


## 授权阻塞证据

- PaperCut EULA：<https://www.papercut.com/help/manuals/ng-mf/common/license/>
- 第 4.5 条限制将软件用于第三方服务/第三方利益、向第三方披露软件、转让或再许可。
- 当前 PaperCut 旧版本下载页只列出 22.x 最新旧版本 22.1.5；原题版本 22.0.5 Build 63914 在官方 release history 可核实，但未列在旧版本下载页中。
- 在获得书面许可前，不把 PaperCut 安装包放入仓库、构建上下文、容器镜像或 GHCR。
