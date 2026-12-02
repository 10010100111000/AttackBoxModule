> Historical selection overview from `docs/web-lab-research-portfolio` at `434f74e3040cff2ec9050a1e5861f0d5aa2d0d12`. Historical statistics and next-machine recommendations are superseded by current `catalog/machine-research.json` and `catalog/web-curriculum.json`.

---

# Web 靶机研究入口

本目录采用“优先研究 HTB/OffSec PG 完整原题，再设计原创单机组合方案”的流程。**当前只做研究与设计储备，不启动靶机制作。**

## 研究文档

1. [HTB / PG Linux Machines 总索引](HTB_PG_LINUX_MASTER_INDEX.md)：HTB 公开索引中的 340 台 Linux 机器逐台目录、难度、发布日期、Writeup 和当前状态；同时记录 PG 社区来源覆盖。
2. [研究轮次记录](WEB_RESEARCH_LOG.md)：每轮候选扩充、组合分析和研究范围决策。
3. [综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：HTB、OffSec PG、TryHackMe 等完整单机靶机及可信 Writeup。
   - HTB：主要研究来源。第 23 轮建立 340 台 Linux 基线，当前 212 台仍待逐台审查；本轮新增 Bamboo、Conversor、Soulmate、Outbound、Artificial、Watcher、Eureka、Monitored、Surveillance、Skyfall、Ouija、EvilCUPS、Strutted、Blurry。
   - OffSec PG：主要研究来源。TheNorthernLights 社区索引有 115 个机器目录，本轮补查剩余 7 台；另有 PG Play 的 17 台社区索引，明确区分 VulnHub-origin 内容。
   - VulnHub：辅助来源，不再作为默认主要扩充方向。
   - 第十一、十二轮通用开源漏洞应用源码研究保留为历史资料，不再主动扩展。
   - Environment 沿用已有分支；Browsed 排除；现有 Lab 以 main 的 `labs/` 目录为准。
4. [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：从完整原题提取真实攻击阶段，设计原创的单机多服务、多应用、多 Challenge 组合。
   - C01–C134：既有 Web-first、服务优先、高难度、多 Flag、HTB/PG/VulnHub 原题组合与模式分析。
   - C135–C148：Bamboo、Conversor、Soulmate、Outbound、Artificial、Watcher、Eureka、Monitored、Surveillance、Skyfall、Ouija、EvilCUPS、Strutted、Blurry。

## 研究重点与产品定位

- 优先研究 HTB Machines 和 OffSec Proving Grounds，特别是 OSCP 风格 Linux 单机靶机。
- VulnHub 可以用于补充灵感，但不作为产品候选扩充的主线。
- PG Play 中源自 VulnHub 的机器需标记原始来源，不与 OffSec 原创/PG Practice 候选混为一类。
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
- 原题参考价值（1–5）
- TryToPwn 产品转化价值（1–5）
- 来源可信度与 Writeup 质量
- Docker 可行性风险
- 单机适配性
- 是否依赖容器逃逸/宿主机逃逸

## 后续研究流程

1. 从 HTB 212 台待审查 Linux backlog 中优先处理 2025–2026 和具有多服务/内部应用关系的机器。
2. 继续寻找更多 OffSec PG Practice/Play 社区索引，并在有权限时与官方机器目录核对。
3. 交叉核对可信 Writeup、服务拓扑、技术栈、版本和完整攻击路径。
4. 将优秀原题的真实攻击阶段组合为原创单机 Lab Design。
5. 只有完成服务关系、Challenge/Flag 划分和 Docker 可行性评估后，才进入制作队列。

原有选题评审和复现门槛仍参考 [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md#选题评审与真实靶机候选)。