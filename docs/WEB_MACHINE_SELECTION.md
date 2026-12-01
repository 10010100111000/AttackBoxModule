# Web 靶机研究入口

本目录采用“先收集优秀完整原题，再研究单机组合方案”的流程。**当前只做研究与设计储备，不启动靶机制作。**

## 研究文档

1. [研究轮次记录](WEB_RESEARCH_LOG.md)：每轮候选扩充、组合分析和研究范围决策。
2. [综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：HTB、OffSec PG、TryHackMe、VulnHub 等完整单机靶机及可信 Writeup。
   - 采用 service-aware 发现策略：Web 不必是初始入口；FTP/SMB/Redis/数据库/监控/API Gateway/邮件/LDAP/Telnet/原始 TCP 等都可以是主要攻击面。
   - 第十三、十四轮继续扩充 PG Linux 原题：Nappa、Dibble、GlasgowSmile、SoSimple、Amaterasu、Photographer、ProStore、PwnLab、Quackerjack 等。
   - 第十五轮补充 HTB Season 10：VariaType、Interpreter、Pterodactyl（条件候选）。
   - 第十六轮补充 PG CTF2、Proving-Grounds-CTF-200-01。
   - 第十七轮新增 HTB：Alert、Headless、FriendZone、Instant、BroScience、Imagery、Editorial、Cohort、MakeSense、Enigma、DevArea、Abducted。
   - 第十八轮新增 VulnHub：Symfonos 1/3/4/5、Joy、Development、Prime:1、WestWild:1.1。
   - 第十九轮新增 VulnHub：Hacker Kid、Mercy、Nagini、HackMePlease、Dobby、Torment。
   - 第二十轮新增 VulnHub：Breach:1、SkyTower、Aragog。
   - 第十一、十二轮的通用开源漏洞应用源码研究保留为历史资料；后续不再主动搜索或审查通用开源漏洞应用。
   - Usage、Intense、OpenAdmin、Nibbles 等现有 Lab 只作参考，不重复制作；Environment 沿用已有分支；Browsed 排除。
3. [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：从完整原题提取真实攻击阶段，设计单机多服务、多应用、多 Challenge 组合。
   - C01–C124：既有 Web-first、服务优先、高难度、多 Flag、HTB/PG/VulnHub 原题组合与模式分析。
   - C125–C127：Breach:1 TLS/PCAP/Tomcat、SkyTower SQLi/Proxy、Aragog WordPress/DB/Cron。
   - C128：加密流量工件 → 隐藏管理接口的组合模式。

## 研究重点

- HTB、OffSec Proving Grounds、TryHackMe、VulnHub 和其他有完整攻击体验的单机靶机。
- 优先选择有可信 Writeup、可追溯服务清单、技术栈、版本和完整攻击路径的候选。
- Web 可以是初始入口、中间发现的服务、管理界面或 API；不要求 Web-first。
- 可以跨不同原题组合真实应用/服务，但必须有自然的业务、文件、凭据、数据流或信任关系。
- 允许一台靶机包含多个独立或链式 Challenge 和多个 Flag。
- 不因技能点重复而排除候选；不考虑多机环境、容器逃逸或宿主机逃逸。
- 不把纯暴力破解作为优先的核心门槛。

## 不再主动研究

- 通用开源漏洞演示应用、可配置漏洞菜单、扫描器 benchmark 和多目标练习平台。
- JavaVulnerableLab、SecureStay、crAPI、vuln-lab、WebSploit 等已有记录只保留为历史资料；除非用户明确指定，不继续源码审计或作为制作队列来源。

## 候选评价

每个完整原题独立记录：
- 原题复刻价值（1–5）
- 组合重构价值（1–5）
- 来源可信度与 Writeup 质量
- Docker 可行性风险
- 单机适配性
- 是否依赖容器逃逸/宿主机逃逸

两项价值不合并为唯一总分。

## 后续研究流程

1. 扩充 HTB、PG、THM、VulnHub 等完整单机原题候选。
2. 核对官方页面、可信 Writeup、服务拓扑、技术栈和攻击路径。
3. 分析哪些原题阶段可以自然组合成一台更丰富的目标主机。
4. 为优质组合建立正式 Lab Design，再决定是否进入制作队列。

原有选题评审和复现门槛仍参考 [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md#选题评审与真实靶机候选)。