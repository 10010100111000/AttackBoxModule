# 靶机资源复用与最终选题计划

**Updated:** 2026-12-02  
**机器清单：** `catalog/machine-research.json`  
**架构指纹：** `catalog/machine-architecture.json`  
**组合研究索引：** `catalog/machine-compositions.json`  
**架构研究：** `docs/MACHINE_ARCHITECTURE_REUSE_RESEARCH.md`  
**PR：** #110

## 当前阶段决策

**候选收集已冻结，进入架构复用与资源成本评估阶段。**

用户确认现有 HTB / OffSec PG 候选数量已经足够，不希望继续无限扩充。下一步不再主动搜索新机器，不启动靶机制作，不创建新 Dockerfile，不构建或发布镜像。

**Java 是最后优先级。** 保留已有 Java 资料和 main 中 Inject 的运行时参考，但在非 Java 方向完成复用矩阵前，不继续扩展 Java 研究或制作计划。

## 1. 当前资源基线

| 来源 | 记录数 | 说明 |
|---|---:|---|
| HTB Linux | 340 | 0xdf 社区索引快照，不代表 HTB 官方完整目录 |
| OffSec PG Linux 社区记录 | 104 | TheNorthernLights 索引 + 本轮已选 Scrutiny 补充；具体 Play/Practice 身份按来源证据标注 |
| PG Play / VulnHub-origin 补充 | 17 | 社区索引明确说明源自 VulnHub，不算 OffSec 原创 |
| **总计** | **461** | 来源记录数，不等于 461 台均已深审或适合制作 |

当前候选状态：HTB 98 条历史候选、OffSec PG 70 条候选记录。其余记录保留为已制作、未审查、暂缓或补充参考。

main 当前有 32 个 Lab 目录；机器资源库中有 25 条 HTB 记录明确映射为 `existing_lab`。候选身份统一使用 `platform:id`，跨平台同名机器不自动合并。

## 2. 候选冻结规则

- 不再新增 HTB、PG 或 VulnHub 候选。
- 只允许修正已有记录的来源、机器身份、版本证据和架构标签。
- 本轮已经挑选的六台 PG 机器同步入架构研究：Flimsy、Sybaris、Fantastic、Clue、Scrutiny、Chatty。
- PG Play 与 PG Practice 必须区分：PG Play 是 VulnHub 社区生成机器；PG Practice 包含 OffSec 自制机器及 PG Play 访问权限。社区 Writeup 未能确认具体官方机器归属时，保留“未独立核实”。
- 不把候选记录数当成制作队列；不自动按候选顺序开始实现。

## 3. 下一阶段工作

### A. Main 去重与身份核对

- 以 main 的 32 个 Lab 目录作为当前实现基线。
- 对候选按 `platform:id` 匹配，核实已有 Lab、同名跨平台机器和历史记录。
- 同名不等于同一原题；只有原始 VM/镜像/题目身份相同才建立 duplicate 关系。

### B. OS Base 复用矩阵

优先核实这些基础环境：

| OS 家族 | 当前研究方向 | 处理 |
|---|---|---|
| Ubuntu 20.04 | Flimsy、Scrutiny 及已有 Python/PHP/Node 候选 | 第一优先：核对发行版、apt 包和可共享 layer |
| Ubuntu 22.04 | Conversor、Socket、Codify、FormulaX、Sandworm 等 | 第二优先：核对真实 OS release 和基础镜像 |
| Debian 12 Bookworm | main 的 Editorial、Forge、Headless、Environment、NodeBlog | 现有基线：检查实际 image manifest/layer digest |
| Ubuntu 24.04 | Imagery、Yummy | 评估是否值得建立独立 base |
| CentOS family legacy | Sybaris | 独立旧系统基线，不强行迁移到现代发行版 |
| OS 未确认 | Clue、Fantastic、Chatty | 暂不计入 OS 复用收益，先核实来源证据 |

SSH 软件包版本只能作为发行版线索，不等于 `/etc/os-release` 或镜像 digest 已确认。

### C. 非 Java Runtime 与服务复用

研究顺序：

1. Python：对照 main 的 Editorial / Forge / Headless，核对 Python 3.8、3.10、3.11、3.12 兼容边界。
2. PHP：对照 main 的 Environment / Usage，核对 PHP 版本、扩展、FPM 与系统库。
3. Node.js：对照 main 的 NodeBlog / Soccer，核对 Node 18/20 和 MongoDB 版本边界。
4. 数据库和网络服务：MySQL/MariaDB、PostgreSQL、Redis、MongoDB、Cassandra、FTP、SMB、SMTP、DNS、SNMP、SSH。
5. 管理平台和代理：APISIX/OpenResty、Grafana、TeamCity、Gitea 等，单独标记服务体积和运行成本。

### D. 单机多 Challenge 与组合

- 优先利用原题本身真实存在的同机服务关系。
- Sybaris：FTP → Redis → Cron；可拆成服务入口、Redis 利用和 Root 权限边界 Challenge。
- Clue：SMB → Cassandra Web → FreeSWITCH → SSH / sudo；保留真实服务边界。
- Flimsy：APISIX → Linux 权限与 apt 配置；可拆分 Web/API 与 Root 阶段。
- Fantastic：Grafana 文件读取 → 数据源凭据 → SSH → disk group。
- Scrutiny：TeamCity → Git/SSH → 邮件和用户身份 → Root。
- Chatty：Rocket.Chat → 本地 maidag 提权。
- 不因多个机器有相同漏洞类型就合并；跨原题组合必须证明组件兼容、业务/数据/身份关系自然且不破坏原题攻击体验。

### E. 镜像空间与运行成本

对每个候选估算并记录：

- OS base layer 是否可共享。
- Runtime 层是否可共享（版本、ABI、扩展一致）。
- 数据库/服务是否独立运行，是否可以复用同一个官方基础层。
- 应用和 Flag 层的独有体积。
- 预计 RAM、启动耗时和额外进程数。
- TeamCity、Rocket.Chat、Cassandra、FreeSWITCH 等重型组件是否值得保留。

实际节省量必须比较 image manifest / layer digest；未构建之前只能给出定性或估算，不能编造 MB 数。

### F. Java 最后处理

Java 方向当前排最后：

- 保留 Strutted、CozyHosting、Eureka、Principal、RedPanda 的现有研究。
- main 的 Inject（Java 11 / Spring Boot 2.6.5 / Spring Cloud Function 3.2.2）仅作现有基线。
- 暂不创建 Java Base，不继续扩展 Java 候选，不安排 Java Lab。

## 4. 最终交付物

下一阶段完成后，必须形成一张逐候选矩阵，每台机器只进入以下一个主分类：

1. **共享 OS Base**：独立 Lab，但复用相同 OS 基础层。
2. **共享 Runtime / Service Template**：复用语言运行时、数据库或服务构建层。
3. **同一 Lab 多 Challenge**：原题本身有真实同机关系，多个 Challenge 共用一个目标实例。
4. **独立重型 Lab**：服务成本高或版本/拓扑独特，保持独立。
5. **暂缓 / 排除**：资料不足、实现成本过高或不符合当前产品方向。

最终再给出预计独立 Lab 数量、基础镜像种类、可复用层数量和潜在空间收益，并交由用户确认制作优先级。

## 5. 当前不执行

- 不再扩充候选机器。
- 不制作新的靶机或 Challenge。
- 不修改现有 Lab Dockerfile、Flag、CI 或 Worker。
- 不创建公共基础镜像。
- 不构建、推送或发布镜像。
- 不把 Java 提前到当前研究队列。
