# Web 靶机研究入口

本目录采用“先收集真实推荐靶机，再研究单机组合方案”的流程。**当前只做研究与设计储备，不启动靶机制作。**

## 研究文档

1. [研究轮次记录](WEB_RESEARCH_LOG.md)：每轮候选扩充、组合分析和研究边界。
2. [Web 综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：HTB、OffSec PG、TryHackMe、VulnHub 等单机候选，以及可复用开源应用素材。
   - 采用 service-aware 发现策略：Web 不必是初始入口，FTP/SMB/Redis/数据库/监控/API Gateway/邮件/Telnet/原始 TCP/SaltStack 等服务也可作为主要攻击面。
   - 第六至第八轮增加 HTB Hard/Insane Linux 候选和单主机多 Flag Fortresses。
   - 第九轮补充 Underpass、Postman、Valentine、Paper、Pit、Pandora、Admirer、Doctor 等 Easy/Medium 服务型机器，以及 JavaVulnerableLab、crAPI、SecureStay、vulnerable-api-lab 等源码素材。
   - 第十轮增加 WhiteRabbit，以及 vuln-lab 的 ClaimDesk、Kestrel Courier、Stagehand 等源码审查素材。
   - 第十一轮进一步核对 vuln-lab 的源码、Ground Truth、Dockerfile 和运行时依赖；Kestrel/Stagehand 标记为自定义故意脆弱应用，GeoServer 标记为真实上游 CVE 组件。
   - Usage、Intense、OpenAdmin、Nibbles 等现有 Lab 标记为参考，不重复制作；Environment 沿用已有分支；Browsed 排除。
3. [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：每轮的单机架构假设与 Docker 研究重点。
   - C01–C60：SSRF/内部应用、DNS/VHost、多业务应用、现代框架、文件管理、服务优先、高级协议与 Hard Linux 组合。
   - C61–C69：SNMP→SeedDMS、SNMP→Pandora FMS、Redis→SSH/Webmin、Rocket.Chat 发现、gRPC、Java 多 Challenge、API 业务逻辑、预订业务链、Django API/WebSocket/GraphQL。
   - C70–C74：WhiteRabbit 状态页/知识库/工作流/备份链，ClaimDesk、Kestrel Courier、Stagehand 源码素材，以及单应用源码审查流程。
   - C75–C77：Kestrel PHP 多 Challenge、Stagehand React/Express 多协议、ClaimDesk 与 GeoServer 的独立/组合边界。

## 研究边界

- 仅规划单台目标主机组成一个 Lab；同一主机可有多个 Web 应用、VHost、端口、数据库和 loopback 服务。
- 不考虑多台目标主机组成的环境、ProLabs 或多机 Challenge Lab。
- 不因技能点重复而排除候选；同一技能在不同应用、版本、侦察过程和攻击路径下仍有研究价值。
- Web 可以是初始入口、中间服务、管理界面、API 或 Webmail；也可以是组合环境中的一个服务，甚至不是初始入口。
- 如果候选没有 Web/API/管理面，只作为服务型攻击链参考，不强行标记为 Web Lab。
- 组合来源可以不同，但必须逐段核实真实组件、版本、漏洞机制和技术栈兼容性。
- 玩家只获得目标 IP 和必要实验说明；不提前透露隐藏站点、漏洞入口或攻击步骤。
- 候选状态不等于复现通过，也不代表已批准制作。
- 单机 Fortress 多 Flag 设计可以参考；不纳入多机 ProLab/Endgame，也不复制其专有素材。
- 多容器参考平台只作为源码/应用素材来源，不把多目标拓扑混成一个目标主机。

## 候选评价

每个候选独立记录：
- 原题复刻价值（1–5）
- 组合重构价值（1–5）
- 来源可信度
- Docker 可行性风险
- 单机适配性
- 是否依赖容器逃逸
- 质量类型：upstream_vulnerable_component / intentionally_vulnerable_custom_app / benchmark_fixture / reference_only

两项价值不合并为唯一总分。

## 后续研究流程

1. 扩充 HTB、PG、THM、VulnHub 和 GitHub 候选库。
2. 为每台机器补充原题页面、可信 Writeup、攻击链和技术栈。
3. 对开源应用素材审查真实路由、数据流、Dockerfile、依赖和 ground truth。
4. 单独分析哪些应用/服务可以在同一目标实例中合理组合。
5. 对有价值的方案建立正式 Lab Design，再决定是否进入制作队列。

原有选题评审和复现门槛仍参考 [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md#选题评审与真实靶机候选)。
