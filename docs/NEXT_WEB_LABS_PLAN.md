# 靶机选题与组合计划：Attack-Technique First

**Updated:** 2026-12-02  
**Canonical machine inventory:** catalog/machine-research.json  
**Technique taxonomy:** catalog/web-competencies.json  
**Composition research:** catalog/machine-compositions.json  
**Architecture evidence:** catalog/machine-architecture.json  
**Detailed research:** docs/MACHINE_ARCHITECTURE_REUSE_RESEARCH.md  
**PR:** #110

## 当前决策

**停止按操作系统或语言框架给候选靶机分组来决定选题。改为攻击技术优先（Attack-Technique First）。**

用户已确认当前 HTB / PG 候选数量足够，候选库冻结。接下来不再寻找新机器，而是从现有候选、148 项组合研究和 main 已有 Lab 中，找出哪些攻击技术与场景变体适合组合在同一个 Lab。

**Java 排最后。** 保留已收集的 Java 资料和 main 中 Inject 的参考，不继续扩展或排制作计划。

## 1. 研究资料基线

| 资料 | 数量 | 用途 |
|---|---:|---|
| HTB Linux | 340 | 社区索引记录 |
| OffSec PG Linux | 104 | 社区索引记录 |
| PG Play / VulnHub-origin | 17 | 补充记录，单独标注来源 |
| **机器来源记录** | **461** | 候选库已冻结，不再扩充 |
| 历史组合研究 | 148 | 作为 Lab 组合方案来源 |
| Web 技能体系 | 31 Topics / 219 Skills | 作为选题主轴 |
| main 现有 Lab | 32 | 用于已实现内容去重与复用参考 |

来源记录、候选状态和逐台来源仍以 machine-research.json 为准。社区 tags 仅作为搜索线索，不能直接证明目标机器实际运行某个组件或漏洞。

## 2. 正确的选题顺序

### 第一层：攻击技术与技能目标

从 catalog/web-competencies.json 选择 Topic 和 Skill，例如：

- SQL Injection：认证绕过、UNION、布尔盲注、时间盲注、二阶注入、文件操作。
- File Handling：文件上传、路径遍历、LFI、XXE、文件解析器差异。
- SSRF：内部枚举、重定向绕过、黑白名单绕过、内部服务链。
- XSS：反射型、存储型、DOM、Blind、CSP、管理员浏览器。
- Authentication / Access Control：登录绕过、会话、MFA、IDOR、角色边界。
- Command Execution：命令注入、参数注入、环境变量、SSTI、反序列化。

### 第二层：选择真实场景和应用

在已经收录的 HTB / PG / VulnHub 资料中，选择支持上述技能的真实应用、漏洞组件和业务流程。

可以来自不同原题，也可以使用不同语言、框架、数据库和原始操作系统。原题 OS 是研究证据，不是候选分组的第一条件。

跨来源拼接时标注为 TryToPwn Composite，不冒充某一台原题的完整复刻。所有漏洞行为和组件都必须真实，不允许使用模拟处理器或伪接口。

### 第三层：组合成一个 Lab

允许以下组合模式：

| 模式 | 说明 | 典型用途 |
|---|---|---|
| Technique Variant Suite | 同一技术的不同场景/变体放进一个 Lab | 多种 SQLi、文件上传绕过、XSS 上下文 |
| Connected Attack Chain | 不同技术构成自然的前后阶段 | SSRF → 内部服务 → 凭据 → SSH |
| Multi-Application Suite | 多个真实应用共存于一个目标 | 多 VHost、不同管理/业务应用 |
| Multi-Service Pivot | Web 与 FTP/SMB/Redis/邮件/数据库等服务形成关系 | 服务枚举、配置泄露、身份切换 |
| Integrated Challenge | 将前面独立场景串成完整综合任务 | 复习多个 Challenge，取得最终 Flag |

优先在一个真实应用中复用多个功能面；如果需要不同应用，可以用不同 VHost、端口和独立进程组织。组合不要求漏洞之间一定构成攻击链：同一 Lab 可以有几个独立入口，分别由不同 Challenge 指定目标。

## 3. Challenge 如何约束学习路线

仓库现有规范已经明确：

- 多个 Challenge 可以通过相同的 lab slug 指向一个 Lab。
- 每个 Challenge 只考察自己的技能子集。
- Challenge 正文和 quiz prompt 说明预期入口、调查目标和提交目标。
- 每个 Challenge 可以拥有自己的 Flag；综合 Challenge 可以复用前置 Flag 或增加新 Flag。
- CI 以 Lab 为单位构建镜像，以 Challenge 为单位验证路径。

因此一个 Lab 可以包含多个 Web 入口和多枚 Flag，而不需要每个 Challenge 都有独立镜像。

**当前默认策略：** 所有设计好的路线都在同一个 Lab 环境中可用，Challenge 通过任务描述限定预期起点和 Flag。现有规范不要求为了阻止所有替代路径而增加复杂权限系统；只要预期路径真实、Flag 与答案一致即可。

## 4. 环境变量 Profile：可选的后续增强

需要区分当前支持和未来能力：

| 能力 | 当前状态 |
|---|---|
| Challenge 的 lab 字段绑定同一个 Lab | 已支持 |
| Challenge 正文/quiz 指定不同入口与 Flag | 已支持 |
| Lab 管理设置环境变量 | 已支持，作用于该 Lab 后续实例 |
| 每个 Challenge 单独选择运行 Profile | 当前内容 schema 未确认支持 |
| Worker 根据所选 Challenge 注入不同 Profile | 需要平台/Worker 合同扩展 |

如果以后需要严格按 Challenge 启动不同路线，可以增加 Challenge profile 元数据，由平台在启动实例时向同一镜像传入类似 TTP_LAB_PROFILE 的非秘密配置：

- profile 选择启用哪些应用/路由、业务数据集或服务组合。
- full profile 启用所有路线，适合综合 Challenge。
- profile 不能生成或随机化 Flag。
- CI 对每个 profile 独立执行真实玩家路径，检查其对应 Flag 与 quiz.answer。

这不是当前已实现功能，不在本阶段修改 Worker 或平台代码。当前先使用已经支持的 Challenge 范围说明。

## 5. 当前 Docker 实现边界

当前仓库的准入约束是一个 Lab 对应一个 Docker 镜像和一个容器；容器内部可以运行多个进程和服务。Worker 多容器编排尚未确认，不按 Docker Compose 多容器作为默认方案。

因此：

- 不同原题的 OS 不同，不代表不能组合。只要真实应用及漏洞组件能在一个兼容的 Linux 目标环境运行，可以选择统一目标 OS 重建应用。
- 必须保留应用受影响版本、依赖和漏洞行为；不能为了统一 OS 改掉漏洞。
- 如果漏洞依赖特定内核、发行版补丁、ABI 或系统服务行为，必须保留该条件。
- 如果不同组件确实无法在当前单容器模型共存，则暂时保持独立，不用宿主机逃逸、特权容器或伪服务强行拼装。

OS、Runtime、数据库和服务版本在组合方案确定后才进入实现评估，不作为最初选题轴。

## 6. 初步技术组合矩阵

以下分组从现有 168 条历史候选记录的 tags、148 项组合研究和 main 已有 Lab 建立。候选 tag 只代表待核查线索，不代表已完成攻击链验证。

| 组合方向 | 技能目标 | 现有资料线索 | 组合方式 |
|---|---|---|---|
| SQLi Variant Suite | Auth Bypass、UNION、Blind、Second-order、File Operations | Gavel、Shared、Watcher、Monitored、Seventeen；C10 / C126；main 的 Trick、Intense、Validation、Usage、Zipping | 多个真实业务查询入口，分别映射独立 Challenge |
| File Processing Suite | Upload、Traversal、LFI、XXE、Parser mismatch | Conversor、Imagery、Chemistry、Snoopy、Pollution、PG Lunar；C08 / C14 / C122 / C129 | 统一文档/媒体/备份流程，不同解析与文件访问边界 |
| SSRF / Internal Service Suite | SSRF variants、Internal Enumeration、API AuthZ | Down、Lantern、Skyfall、Gofer、Response、Health、Fulcrum、Travel；C01 / C09 / C116；main Forge | 一个或多个真实 URL-fetch 功能，指向真实内部应用/服务 |
| XSS / Browser Suite | Reflected、Stored、DOM、Blind、CSP、Cross-user | Guardian、Imagery、Caption、Corporate、Mailroom、Extension、Stacked、CrossFit；main Headless、Alert、WonderCMS | 多种真实浏览器上下文和管理员审核路线 |
| Identity / Access Suite | Login Bypass、MFA、Session、IDOR、Role Boundary | Soulmate、Bamboo、Previous、Pandora、Brainfuck、Writer、Gavel、Guardian | 同一业务系统中的多账户、角色和状态边界 |
| Command Execution Suite | Command Injection、Argument Injection、SSTI、Deserialization | Imagery、Eureka、Caption、Surveillance、CozyHosting、TwoMillion、Doctor 等 | 多个真实输入/解析/执行边界，独立 Challenge |
| Network Service Pivot Suite | API/Management、Credential Pivot、Service Access | Sybaris、Clue、Flimsy、Fantastic、Scrutiny、Chatty | Web 与真实网络服务共存；多个入口或连贯服务链 |

这张矩阵是现有资料的整理入口，不是制作批准清单。后续必须逐个来源核实，尤其不能把工具标签或 Writeup 辅助服务当成目标漏洞。

## 7. 空间节省如何计算

合并一个 Lab 不一定自动比多个镜像小。GHCR/Docker 可能已经按相同 layer digest 复用基础层；组合镜像也可能因为额外 Runtime、数据库和服务而变大。

每个方案需要比较：

1. 独立镜像的唯一 layer digest 与压缩层大小。
2. 组合镜像新增的唯一层、运行时和应用依赖。
3. 单个实例的 RAM、进程数、启动耗时。
4. 多个 Challenge 是否真正复用同一份应用和服务。
5. 构建、健康检查、重置和维护复杂度。

只有当组合带来更多有效 Challenge，且镜像/运行资源成本合理时才采用。不要只为减少 Lab 数量而创建一个巨型容器。

## 8. 下一阶段执行顺序

1. 冻结候选集，不再搜索新机器。
2. 使用 31 Topics / 219 Skills 建立现有候选到攻击技术的映射。
3. 核对每组候选的真实攻击路径、输入面和受影响组件。
4. 先形成 3–5 个最有价值的组合方案，明确每个 Lab 内有哪些应用/服务和 Challenge。
5. 为每个 Challenge 定义起点、目标、Flag 自然位置与 CI 验收。
6. 对照当前单镜像/单容器边界做技术兼容性和资源评估。
7. 形成最终组合清单和空间收益估算，提交用户确认后才恢复制作。

## 9. Java 最后

Java 方向保留现有研究，但在非 Java 技术组合和资源评估完成之前，不继续扩充、不安排制作。main 的 Inject 仅作为已存在的 Java Lab 参考。

## 当前不执行

- 不增加候选机器。
- 不制作新的 Lab、应用或 Challenge。
- 不修改现有 Dockerfile、Flag、Worker 或平台运行逻辑。
- 不构建公共基础镜像，不发布新镜像。
- 不把 OS Base 或 Java 作为当前选题主轴。
