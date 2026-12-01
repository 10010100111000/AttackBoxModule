# 靶机资源统计与架构复用研究计划

**Updated:** 2026-12-02  
**机器清单：** `catalog/machine-research.json`  
**架构指纹：** `catalog/machine-architecture.json`  
**组合研究索引：** `catalog/machine-compositions.json`  
**详细组合研究：** `docs/WEB_LAB_COMPOSITION_PROPOSALS.md`

## 当前决策

**暂停新增 Lab 制作。** 当前工作阶段只做资料收集、机器统计、技术栈分类、底层环境复用和单机组合分析。不得按候选清单直接开始制作，也不创建新靶机镜像。

## 当前资料基线

| 来源 | 收录记录 | 说明 |
|---|---:|---|
| HTB Linux | 340 | 0xdf 社区机器索引快照，不代表 HTB 官方完整清单 |
| OffSec PG Linux | 103 | TheNorthernLights 社区 walkthrough 索引，平台归属仍需逐台核实 |
| PG Play 补充 | 17 | 来源仓库明确标注为 VulnHub-origin，不计作 OffSec 原创 |
| **合计** | **460** | 记录数，不等于 460 台均已深度审查 |

当前状态：HTB 有 25 条映射到现有 Lab、98 条历史候选记录、217 条未审查；PG 社区索引有 69 条历史候选记录、27 条未审查，其余为暂缓/排除/资料不完整。候选记录不代表版本、漏洞和 Docker 复现已核实。

## 研究工作流

### 1. 完整候选资料

- 优先 HTB Machines 与 OffSec Proving Grounds，重点 OSCP 风格 Linux 单机。
- VulnHub 作为补充；PG Play 中的 VulnHub-origin 必须标明原始来源。
- 逐条保留来源链接、难度、操作系统、现有 Lab 对应关系和审查状态。
- 继续补充社区索引未覆盖的机器，不把社区快照称为官方完整目录。

### 2. 底层架构指纹

每台候选记录可识别的技术栈信号：

- OS / 发行版与基础镜像家族
- 语言 Runtime
- Web Server / Reverse Proxy
- 框架与业务应用
- 数据库、缓存和消息服务
- 网络服务与管理面
- 本机 loopback 服务、端口和进程关系

当前架构 JSON 的统计来自社区索引标签。标签只用于发现线索，不代表已确认的安装清单、精确版本或同机拓扑。逐台深审时必须回到原题和可靠 Writeup 核实。

### 3. 复用分级

| 复用级别 | 判断条件 | 处理方式 |
|---|---|---|
| 基础镜像层复用 | OS、系统库和构建基础兼容 | 多个独立 Lab 共用 Docker build base |
| Runtime 层复用 | 语言版本、扩展和运行依赖兼容 | 共用 PHP/Python/Node/Java Runtime 层 |
| 服务模板复用 | 数据库、代理或网络服务配置兼容 | 复用构建模块，不共享题目数据和 Flag |
| 同一 Lab 环境复用 | 应用、服务、权限和网络边界可在一个目标实例中共存 | 多个 Challenge 指向同一 Lab |
| 单机组合 | 有真实业务、文件、凭据、身份、数据流或信任关系 | 设计一个连贯的多阶段目标 |
| 保持独立 | OS/内核/依赖冲突，或攻击路径没有真实联系 | 独立 Lab，不强行拼接 |

### 4. 组合研究

- 以 #109 的 148 项组合研究为起点，继续补充 HTB / PG 的真实单机案例。
- 识别不同原题之间可以共享的环境组件，以及可以组合的服务/攻击路径。
- Web 不必是初始入口；FTP、SMB、SNMP、DNS、代理、邮件、数据库和管理服务均可成为入口。
- 不因知识点重复而淘汰候选；但也不能只因为标签相同就合并。
- 每个组合都要说明真实组件、来源、同机拓扑、连接关系、资源成本和不应组合的边界。

### 5. 空间成本分析

优先统计哪些层可复用，再估算最终独立目标镜像数量和磁盘收益：

- 同一基础镜像层可被多少 Lab 共享。
- 哪些 Runtime/数据库层可做成公共构建层。
- 哪些服务必须随目标单独打包。
- 哪些候选可以合成同一个目标实例。
- 镜像体积估算需区分共享层与每个 Lab 的独有层，不能简单相加或把压缩层重复计数。

本阶段不构建新靶机镜像；空间收益先给出基于依赖和层结构的估算，未来只有在用户批准制作后才用实际构建数据校正。

## 当前架构共现线索

以下为标签共现的研究线索，不是已确认的兼容组合：

- Python + Flask：33 条
- PHP + Laravel：8 条
- Node.js + Express：7 条
- Java + Tomcat：5 条
- Java + Spring Boot：4 条
- Python + Django：4 条
- PHP + WordPress：6 条

完整机器关联和逐条标签见 `catalog/machine-architecture.json`。

## 完成标准

在恢复 Lab 制作前，至少完成：

1. HTB / PG 候选来源与统计口径清楚，未审查机器有明确状态。
2. 现有 Lab 已从候选集中去重。
3. 候选机器具有可追溯的架构指纹；未经核实的标签明确标记。
4. 完成主要 Runtime / 数据库 / Web 服务家族的复用分析。
5. #109 的组合研究全部保留并结构化索引。
6. 对优先组合给出真实同机拓扑、兼容性、资源成本和风险。
7. 形成“共享基础层 / 共用运行环境 / 合并为一个 Lab / 保持独立”四类最终建议。
8. 最后再制定制作顺序，并交由用户确认。

## 不在当前阶段执行

- 不开始 Conversor、Bamboo、Artificial 等候选的制作。
- 不新增 Dockerfile、靶机应用或测试攻击链。
- 不生成或发布新镜像。
- 不修改 Worker、部署、平台调度和运行时架构。


## 第一轮架构复用研究结果

第一轮 Python/Flask 研究见 [`docs/MACHINE_ARCHITECTURE_REUSE_RESEARCH.md`](MACHINE_ARCHITECTURE_REUSE_RESEARCH.md)。重点结论：社区 tags 混合目标组件与 Writeup 辅助脚本；不能把 Python+Flask 标签共现数直接当作目标环境数。main 已有 Editorial、Forge、Headless 作为 Python 3.11 / Debian Bookworm 基线；新候选必须先按 `platform:id` 去重，再评估共享基础层。
