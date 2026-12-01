# 靶机候选与架构复用研究

## 数据职责

- `catalog/machine-research.json`：机器候选、来源、难度、状态和总量统计的唯一来源。
- `catalog/machine-architecture.json`：从机器标签生成的技术栈指纹、组件统计和潜在复用家族；不是逐台技术审计结论。
- `catalog/machine-compositions.json`：PR #109 的 148 项单机组合研究索引；所有条目均为研究资料，不代表已批准制作。
- `catalog/web-curriculum.json`：现有 Lab、Challenge、Web 技能覆盖和 CI 证据。
- `docs/WEB_LAB_COMPOSITION_PROPOSALS.md`：组合研究完整说明。
- `docs/WEB_MACHINE_CANDIDATE_CATALOG.md`、`docs/HTB_PG_LINUX_MASTER_INDEX.md`、`docs/WEB_RESEARCH_LOG.md`：保留的详细候选、来源和历史研究资料。当前机器数量和状态以 machine-research.json 为准。

## 来源优先级

1. HTB Machines
2. OffSec Proving Grounds，优先 OSCP 风格 Linux 单机
3. VulnHub 作为补充；PG Play 中明确源自 VulnHub 的机器必须标注原始来源

## 当前阶段

**暂停新增 Lab 制作。** 先完成资料统计、架构指纹、基础镜像/Runtime 复用分析和单机组合研究。不得直接按候选列表启动制作。

## 复用原则

- 相同 OS/发行版可评估共享基础镜像层，但不能据此认定应用环境相同。
- 相同 Runtime/框架可评估共享构建层，必须核对版本、扩展、系统库和依赖。
- 多个 Challenge 可复用一个 Lab；只有真实服务、数据、身份或业务关系支持时才组合。
- 不因知识点重复而淘汰好候选；也不因标签相同而机械合并。
- Web 不必是初始入口；网络服务、代理、邮件、数据库和管理面都可以成为主要攻击面。
- 不制作依赖容器逃逸或宿主机逃逸的题目。
- 不把纯暴力破解作为主要推进门槛。
- 不再主动研究用户可自行配置的通用漏洞演示应用；优先真实完整靶机。

## 证据和状态

候选已收录不等于完成逐台技术审查。社区标签只能用于提出架构假设；确认复用前，必须核实真实组件/版本、服务拓扑、文件和凭据关系、Docker 可行性及资源成本。

## 恢复制作的准入条件

完成主要候选统计、现有 Lab 去重、架构家族分析和组合方案评估后，再提出制作顺序。制作队列恢复前必须单独获得用户确认。


## main 去重与跨平台同名规则

- 机器身份按 `platform:id` 识别，不按名称单独识别。
- 当前 main 有 32 个 Lab 目录；资源库中有 25 条 HTB 记录已映射为 `existing_lab`。
- 同名跨平台记录（例如 HTB Nibbles 与 PG 索引 Nibbles）先保留为独立来源；只有确认是同一原始 VM/镜像才合并记录。
- 制作队列暂停期间不新增制作项；恢复时必须先与 main 做身份去重。
