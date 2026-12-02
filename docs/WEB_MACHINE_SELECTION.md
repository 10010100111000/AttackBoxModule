# 靶机候选与 Lab 组合选型规范

## 核心原则：Attack-Technique First

选题先看攻击技术和技能目标，再选真实应用/组件，最后才确定 OS、Runtime 和服务包装方式。

权威技能分类为 `catalog/web-competencies.json`（31 Topics / 219 Skills）。机器库和组合研究只提供来源候选与实现证据，不替代技能分类。

## 候选集状态

- 当前机器库保留 461 条来源记录；候选收集已冻结，不再主动扩充。
- #109 的 148 项组合研究全部保留。
- 现有 main 有 32 个 Lab，作为已实现内容和可复用环境参考。
- 机器身份使用 `platform:id`，同名跨平台机器不自动视为同一原题。
- Browsed 按用户要求排除，不进入组合或制作计划。
- Java 资料保留，但 Java 排最后。

## 选题流程

1. **确定 Topic / Skill**：例如 SQLi 的 UNION、Blind、File Operations，或 SSRF 的内部枚举、重定向绕过。
2. **选择真实场景**：从现有 HTB / PG / 补充来源中选择真实应用、受影响组件和业务行为。
3. **组合应用与服务**：可以同一应用多漏洞，也可以多个真实应用、多 VHost、多个端口和本机服务；可以跨不同原题和不同原始 OS。
4. **设计 Lab**：一个 Lab 承载一个或多个相关技术场景，支持多个独立入口和多个 Challenge。
5. **设计 Challenge / Flag**：每个 Challenge 指定预期起点、技能范围、目标和 quiz Flag；综合 Challenge 可串联前置路线。
6. **检查实现兼容性**：最后检查 Linux OS、语言 Runtime、数据库、服务端口、依赖和资源成本。

## 可接受的组合模式

- **Technique Variant Suite**：同一攻击技术的多个不同变体放进一个 Lab，例如多种 SQLi 查询上下文。
- **Connected Attack Chain**：不同技术组成真实前后阶段，例如 SSRF → 内部服务 → 凭据 → SSH。
- **Multi-Application Suite**：多个真实应用共享一个目标环境，不要求来自同一原题。
- **Multi-Service Pivot**：Web 与 FTP、SMB、Redis、邮件、数据库、管理面等服务形成关联。
- **Integrated Challenge**：一个综合 Challenge 复用多个专项 Challenge 的环境和 Flag。

跨原题组合应标记为 TryToPwn Composite，不冒充单一原题的完整复刻。必须保留真实漏洞行为、真实组件和受影响版本，不使用模拟接口。

## OS 与 Runtime 的正确角色

- 原题 OS 是复现证据，不是选题分组轴。
- 如果应用和漏洞行为能在同一个受支持 Linux 环境运行，可以在统一目标 OS 上重建，不必复制原题发行版。
- 若漏洞依赖特定内核、发行版补丁、ABI 或服务行为，则必须保留相应条件。
- 当前准入为一个 Lab 一个 Docker 镜像和一个容器；容器内可运行多个真实服务/进程。Worker 多容器编排未确认，不将多容器 Compose 当作默认。
- 如果不同组件无法在单容器模型共存，保持独立或暂缓，不强行拼接。

## Challenge 如何约束路线

当前 Challenge 使用 `lab` 字段绑定 Lab；正文和 quiz prompt 定义学习起点、目标和 Flag。多个 Challenge 可指向同一个 Lab，分别完成不同技术目标。

当前策略允许真实替代路径，不要求为了阻止提前获取 Flag 而加入不必要的权限系统。题面要准确描述预期路线，Flag 要放在漏洞能够自然触达的业务数据或文件位置。

Flag 仍由 CI 生成版本化静态值，并同步镜像目标数据、Manifest 与 quiz.answer；容器启动不随机生成 Flag。

## 环境变量 Profile 的边界

- 当前平台环境变量设置是 Lab 级别，应用于后续启动实例；Challenge schema 尚未确认支持独立 profile。
- 如果未来需要每个 Challenge 启动不同路线，可增加 Challenge profile 字段，并由平台/Worker 将选定 profile 作为非秘密环境变量（例如 `TTP_LAB_PROFILE`）传入。
- Profile 只选择启用的应用、路由或数据集，不生成/随机化 Flag。
- 这需要平台/Worker 合同扩展，本阶段只做设计，不修改运行逻辑。

## 空间与成本评估

组合不一定比多个镜像小。需要比较唯一 OCI layer digest、压缩层大小、Runtime/数据库新增依赖、RAM、进程数和维护复杂度。若独立镜像已经共享相同 base layers，合并可能没有明显存储收益。

## Java

Java/Spring/Tomcat 保留为最后方向。非 Java 技术组合、Challenge 映射和资源成本评估完成前，不扩展 Java 候选、不制定 Java 制作队列。
