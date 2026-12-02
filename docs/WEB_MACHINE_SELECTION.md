# 靶机候选与架构复用研究

## 数据职责

- `catalog/machine-research.json`：机器候选、来源、难度、平台身份和状态的唯一来源。
- `catalog/machine-architecture.json`：OS / Runtime / 服务架构指纹、来源核实结果和复用家族。
- `catalog/machine-compositions.json`：PR #109 的 148 项单机组合研究索引；全部为研究资料，不代表制作批准。
- `catalog/web-curriculum.json`：现有 Lab、Challenge、Web 技能覆盖和 CI 证据。
- `docs/MACHINE_ARCHITECTURE_REUSE_RESEARCH.md`：技术栈、PG 多服务机器、OS Base 和 Java 延后策略。
- `docs/NEXT_WEB_LABS_PLAN.md`：当前候选冻结后的下一阶段执行计划。

## 来源优先级与来源边界

1. HTB Machines。
2. OffSec PG Practice：优先研究 OffSec 自制的 OSCP 风格 Linux 单机。
3. OffSec PG Play：作为补充；官方说明其机器由 VulnHub 社区生成。
4. 其他 VulnHub：仅作为补充来源。

社区 walkthrough 标注为 PG，不足以单独确认具体属于 PG Play 还是 PG Practice。未核实的机器必须保留来源不确定性。

## 当前阶段：候选冻结

**当前候选集已足够，停止扩充。** 机器库当前有 461 条来源记录。下一步只做 main 去重、架构复用、单机多服务组合和空间成本分析。

## main 去重

- 当前 main 有 32 个 Lab 目录，机器资源库有 25 条 HTB 记录明确映射为 `existing_lab`。
- 机器身份按 `platform:id` 识别，不按名称单独识别。
- HTB Nibbles 与 PG 索引 Nibbles 先保留为两个来源记录；只有原始 VM/镜像身份被确认相同才合并。
- 任何候选进入制作计划之前，都必须重新对照 main。

## 技术复用原则

- 相同 OS / 发行版可评估共享 OS base layer，但不能据此认定应用环境相同。
- 相同 Runtime 只有在版本、ABI、扩展和系统库兼容时才能共享 Runtime 层。
- 数据库、代理和网络服务可以复用构建模板，但题目数据、凭据、Flag 和服务边界必须隔离。
- 同一 Lab 多 Challenge 优先利用原题真实存在的服务、数据、身份和信任关系。
- 不因知识点重复而淘汰好候选，也不因标签相同而机械合并。
- 不制作依赖容器逃逸或宿主机逃逸的题目。
- 不把纯暴力破解作为主要推进门槛。

## 当前选中的 PG 研究样本

本轮只整理已经选中的 Sybaris、Clue、Flimsy、Fantastic、Scrutiny、Chatty；不再追加机器。具体技术栈、来源证据和复用判断见 `docs/MACHINE_ARCHITECTURE_REUSE_RESEARCH.md`。

## Java 优先级

**Java 排最后。** 保留已有 Java 候选和 main 的 Inject 运行时作为参考；在 Python、PHP、Node、数据库、网络服务及 OS 基础层复用分析完成前，不继续扩展 Java 研究或制定 Java 制作计划。

## 下一阶段交付

最终将所有候选归入：共享 OS Base、共享 Runtime/Service Template、同一 Lab 多 Challenge、独立重型 Lab、暂缓/排除。完成后再给出独立 Lab 数量、基础镜像种类、共享层数量和空间收益估算，交由用户确认制作优先级。
