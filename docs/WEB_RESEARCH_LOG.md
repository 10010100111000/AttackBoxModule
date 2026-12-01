# Web 靶机研究记录

本文件记录每轮研究新增了哪些候选和设计产物。候选详情和组合分析分别维护在独立文档中。

## Round 01 — 2026-12-02

- [Web 综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：HTB 与 OffSec PG 第一批单机候选。
- [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：SSRF 内部应用、DNS/VHost、多业务应用、现代框架/本机服务、文件管理/上传等组合假设。
- PR：[ #109 ](https://github.com/10010100111000/AttackBoxModule/pull/109)。

## Round 02 — 2026-12-02

新增来源和候选：
- OffSec PG：Readys、Silicon、Lunar、My-CMSMS、Photographer、Potato、ProStore、PwnLab、Quackerjack、CTF-200-01/03/04。
- TryHackMe：Extract、SSRF 房间及 Web Application Pentesting 路线。
- VulnHub：DC 系列、SickOS 1.1/1.2、Stapler。
- 读取 PG Walkthroughs 仓库逐台 README，交叉检查 Amaterasu、Apex、Banzai、Lunar、Readys 的攻击链摘要。

新增组合研究：
- C06 Readys：WordPress LFI → Redis → Web Shell。
- C07 Silicon：Winter CMS + Kortex Lite 双 Web 应用。
- C08 Lunar：源码泄露 → PHP 逻辑缺陷 → LFI / Log Poisoning。
- C09 Extract：SSRF/gopher → 内部 Next.js → 认证与 2FA。
- C10 DC-9：SQLi → LFI → Port Knocking → SSH。
- C11 SickOS 1.1：Squid Proxy → Wolf CMS → SSH。
- C12 SickOS 1.2：WebDAV PUT → PHP 执行 → Cron。
- C13 Stapler：多端口多服务综合枚举。

研究边界继续遵守：
- 一个 Lab 只有一台目标主机；允许同机多服务、多应用和内部监听服务。
- 不因知识点重复排除候选。
- 不考虑多机网络环境。
- Environment 沿用已有分支，Browsed 排除。
- 本轮只扩充研究文档，不启动靶机实现。

## 后续轮次

每轮新增候选和组合分析都追加独立轮次记录，并同步更新候选库与组合研究文档。正式 Lab Design 与制作队列另行审批。


## Round 03 — 2026-12-02

研究方向调整：不要求 Web 是初始入口，也不要求 Web 是主要漏洞类别。服务类攻击面（FTP、SMB、Redis、数据库、监控、API Gateway、邮件、代理、DNS、原始 TCP 等）均可进入候选；只要同一目标主机上有值得研究的 Web 应用/管理面/API，或可与 Web 场景合理组合即可。

新增 HTB 候选：
- Chemistry、CozyHosting、BoardLight、Analytics、Bank、Blocky、Paperwork、Slonik、Editor、TwoMillion、Nexus、Orion、Reactor、Fireflow。

新增 PG 服务优先候选：
- Clue、Fantastic、Monitoring、Flimsy、Chatty、Catto、Djinn3、Hetemit、Election1、Exfiltrated、GLPI、Pelican、Fowsniff、Bratarina、Exghost。

新增组合研究：
- C14 Chemistry：文件解析器 → SQLite / 本机服务。
- C15 BoardLight：ERP → 本机权限边界。
- C16 Monitoring：监控平台 → Secrets → Host。
- C17 APISIX：API Gateway → 后端服务。
- C18 Rocket.Chat：协作应用 → 身份/管理边界。
- C19 Catto：GraphQL / Development Server → Host。
- C20 Djinn3：原始 TCP 凭据 → Web SSTI。
- C21 Mail/Webmail：邮件服务 → Webmail/凭据 → Host。

本轮新增参考来源：
- [PG Walkthroughs 索引](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs)：读取 README 中 Clue、Fantastic、Monitoring、Flimsy、Chatty、Catto、Djinn3 等条目。
- [HTB Writeups Knowledge Graph](https://github.com/momenbasel/htb-writeups)：按 Web、服务、二进制和系统方向发现机器。
- [TryHackMe Network Services](https://tryhackme.com/room/networkservices)：服务枚举和利用方向。
- [TryHackMe Linux PrivEsc](https://tryhackme.com/module/privilege-escalation-and-shells)：单机本地提权机制参考。

研究边界：
- 每个 Lab 仍只有一台目标主机；不考虑多机网络环境。
- 不因 Web 技能点或服务技术重复而排除候选。
- Web 可为初始入口、中间服务、管理面、API 或 Webmail。
- Environment 沿用已有分支；Browsed 排除。
- 本轮仅更新研究文档，不启动靶机实现。
