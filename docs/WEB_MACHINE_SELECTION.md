# Web 靶机研究入口

本目录采用“优先研究 HTB/OffSec PG 完整原题，再设计原创单机组合方案”的流程。**当前只做研究与设计储备，不启动靶机制作。**

## 研究文档

1. [研究轮次记录](WEB_RESEARCH_LOG.md)：每轮候选扩充、组合分析和研究范围决策。
2. [综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：以 HTB 和 OffSec Proving Grounds 为主要来源，VulnHub/THM/社区 Writeup 为补充。
   - HTB：主要研究来源，覆盖 Easy–Insane Linux 单机机器。
   - OffSec PG：主要研究来源，重点 OSCP 风格 Linux 单机与真实枚举/利用/提权过程。
   - VulnHub：辅助来源，保留经典 Boot2Root 和独特组合设计，不作为默认主要扩充方向。
   - THM/其他社区：按完整单机攻击体验择优补充。
   - Web 不必是初始入口；FTP/SMB/Redis/数据库/监控/API/邮件/LDAP/内部 loopback 服务均可成为攻击面。
   - Round 18–22 的 VulnHub 研究保留为历史资料；Round 23 起以 HTB/PG 为主。
   - Environment 沿用已有分支；Browsed 排除；现有 Lab 只作去重和覆盖参考。
3. [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：从完整原题提取真实攻击阶段，设计原创的单机多服务、多应用、多 Challenge 组合。

## 研究重点与产品定位

- 优先研究 HTB Machines 和 OffSec Proving Grounds，特别是 OSCP 风格 Linux 单机靶机。
- VulnHub 可以用于补充灵感，但不作为产品候选扩充的主线。
- 优先选择能体现 TryToPwn 特色的体验：自主侦察、隐藏服务发现、真实业务/凭据/文件关系、多阶段推进、多 Challenge/Flag。
- 公开原题仅用于研究攻击路径和设计理念；正式 Lab 应有原创业务背景和组合，不照搬专有题目内容、名称、Flag 或 Writeup。
- Web 可以是初始入口、中间服务、管理界面或 API；也可以由其他服务先提供线索。
- 一台 Lab 对应一台目标主机；允许同机多个服务、VHost、数据库和 loopback 服务。
- 允许多个独立或链式 Challenge/Flag；不因知识点重复而淘汰好题。
- 不考虑多机环境、容器逃逸或宿主机逃逸；不以纯暴力破解作为核心门槛。

## 不再主动研究

- 通用开源漏洞演示应用、可配置漏洞菜单、扫描器 benchmark 和多目标练习平台。
- JavaVulnerableLab、SecureStay、crAPI、vuln-lab、WebSploit 等已有记录只保留为历史资料；除非用户明确指定，不继续源码审计。

## 候选评价

每个完整原题独立记录：
- 原题复刻/参考价值（1–5）
- TryToPwn 产品转化价值（1–5）
- 来源可信度与 Writeup 质量
- Docker 可行性风险
- 单机适配性
- 是否依赖容器逃逸/宿主机逃逸

## 后续研究流程

1. 优先扩充 HTB Linux Machines。
2. 扩充 OffSec PG/OSCP 风格 Linux 单机机器。
3. 交叉核对可信 Writeup、服务拓扑、技术栈、版本和完整攻击路径。
4. 将优秀原题的真实攻击阶段组合为原创单机 Lab Design。
5. 只有完成服务关系、Challenge/Flag 划分和 Docker 可行性评估后，才进入制作队列。

原有选题评审和复现门槛仍参考 [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md#选题评审与真实靶机候选)。