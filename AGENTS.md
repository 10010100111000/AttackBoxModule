# Agent Instructions — TryToPwn Lab Production

本仓库的 Agent 执行入口。目标是从第一次制作开始交付完整、真实、可运行、可教学的 Lab；不建立既有 Lab 后审查、补救或批量整改流程。

## 任务范围与路由

1. 用户指定新 Lab 或继续尚未交付的 Lab 时，按 LAB_PRODUCTION_PLAYBOOK.md 完成研究、设计、实现、验收和交付。
2. 用户只要求修改某份 Challenge 文案时，按 CHALLENGE_AUTHORING.md 与格式合约处理被明确指定的内容；不得因此启动整台既有 Lab 的后审查。
3. 不主动审查、重写或整改已完成的 Lab。用户明确指定已有 Lab 的具体变更时，只执行该项变更，不自动恢复旧后审查工作流。
4. 不创建独立的后审查提示词、历史审计台账、逐台 review 报告或重复的状态清单。
5. 每台正在制作的 Lab 使用独立分支和 PR；不修改无关 Lab，不把多个 Lab 的实现混入同一 PR。全局规范修改单独提交。
6. 开始前核对 main、当前 Lab、现有 PR/分支、catalog/web-curriculum.json 和 catalog/web-competencies.json。目录和历史计划不能代替当前仓库事实。

## 权威规范与冲突顺序

- 制作流程、业务/数据/漏洞/CI/交付：docs/LAB_PRODUCTION_PLAYBOOK.md
- 玩家可见正文、Summary、Quiz、Hint、入口披露和内容质量：docs/CHALLENGE_AUTHORING.md
- Challenge YAML/Quiz 解析格式：docs/CHALLENGE_AUTHORING_STANDARD.md
- 分类和 Tag：docs/CHALLENGE_TAXONOMY.md
- Writeup：不作为 Lab/Challenge 的默认交付项；只有用户明确要求时才编写。
- 平台实际支持的 Markdown 字段：AttackBox content authoring 与 AttackBox 当前解析器/测试。

冲突处理：用户本轮明确要求 > 平台实际解析器和发布行为 > 本文件 > Lab Production Playbook > 各专项规范 > 历史计划/报告。发现影响正确性、数据安全、漏洞真实性或发布的冲突时，先核实，不猜测。

## 不可违反的制作原则

1. 先设计真实业务，再设计漏洞和题目。先确认业务对象、用户角色、权限关系、数据模型和正常状态流转；不得先写利用链再拼空壳网站。
2. 数据库必须有符合业务的初始数据。每台 Lab 明确哪些表/集合必须预置、哪些允许为空、数据数量/关系和生成方式。全新启动后验证实际 Seed；不能把 Migration 成功、表存在或 API 返回 200 当作数据完整。
3. 业务必须真实可用。页面、API、搜索、表单、身份状态、角色权限和数据关系形成闭环。不得用静态成功响应、假 API、空列表或仅为攻击链服务的孤立记录冒充完整业务。
4. 漏洞必须真实。使用真实组件/版本和真实漏洞机制；自主训练漏洞必须如实说明，不冒称 CVE。不得添加只供测试的后门或伪造攻击结果。
5. Flag 位置由真实漏洞和业务决定，不限定为文件；可以位于数据库、受保护 API、授权后的前端页面/状态、会话/缓存或文件等业务对象。必须从预期玩家路径取得，版本稳定，并与 Manifest/Quiz 一致；禁止公开静态资源、未授权页面或测试通道提前泄露。
6. 同一 Lab 的 Challenge 可以按真实攻击链上的学习里程碑渐进拆分。每道题不依赖其他题目的完成记录或运行时成果，但其覆盖范围和起点应符合渐进目标：Web 阶段直接提供 Web 应用入口，不要求端口扫描或服务发现；User/Root 等更深阶段应从基础侦察开始，覆盖到达本阶段目标所需的真实前序步骤。阶段间可以重叠，玩家无需先完成前一题；不得写成“已有 Shell 后继续”，也不得为凑阶段添加原靶机不存在的服务、账户或漏洞。
7. Challenge 正文应简洁介绍靶机业务背景和总体任务，不必为 Web/User/Root 各自编造不同业务背景。Quiz/Hint 负责按当前渐进阶段引导学习；Web 阶段从直接提供的 Web 应用入口开始，不做端口扫描；较深阶段从基础侦察开始并覆盖到本阶段目标。是否拆分、如何披露入口，均以原靶机真实攻击链和学习目标为准。
8. 玩家可见内容必须达到可发布质量。自然简体中文；Summary、正文、Quiz、Hint 分工明确；只保留必要的技术英文；不写平台已经展示的 IP/启动方式/默认端口等无关说明，不凑题，不猜答案，不泄露解法。
9. 测试必须证明真实初始状态和真实玩家路径。工程检查与玩家侧 E2E 分开。测试不得先创建/补齐本应由正式 Seed 提供的数据，再用这些数据证明靶机初始状态正确。
10. 不得用文档代替验证。README、计划、测试名称和 Agent 自述都不是证据。只报告实际执行且可追溯到当前提交/镜像的结果。
11. 所有 Lab 遵守 LAB_PRODUCTION_PLAYBOOK.md 的统一镜像版本与发布门禁；镜像版本与 Flag 版本独立，正式镜像不可覆盖；PR E2E 与 main 正式镜像允许是不同 Digest，但必须来自同一已合并源码和一致构建配置，main 发布后记录真实 Digest。不得按靶机名称硬编码永久发布排除，也不得绕过真实发布阻断。

## 仓库整洁约束

- 不为每台 Lab 默认生成 research.md、implementation.md、validation.md、review.md 或其他过程报告。
- 常规运行事实放在 labs/<slug>/README.md；机器状态、技能映射和 CI 证据维护在 catalog/web-curriculum.json；技能定义维护在 catalog/web-competencies.json。
- 只有存在长期复用价值、无法合理放入 README/catalog 的独特技术资料时，才新增研究文档；不要复制已有计划、catalog、CI 日志或审查结论。
- 不创建后审查提示词、审计记录页、人工签字表或第二份靶机清单。已完成 Lab 的清单和技能映射是正式产品数据，应维护现有来源，不另建重复统计。

## 完成定义

Lab 只有在最终 PR 提交上完成真实业务、数据库初始数据、权限边界、容器启动/重启、Flag/Manifest/Quiz 一致性、玩家侧 E2E、Challenge 内容、必要的浏览器体验和发布产物核对后，才能声明完成。任何未验证项必须明确列出；不得以缩小测试范围、删业务、放宽断言或补造测试数据来制造 PASS。


## 镜像构建、E2E 与正式发布（强制执行）

- PR 阶段：对受影响 Lab 构建测试镜像，执行启动/Healthcheck、必要业务工程检查和该 Lab 必需的玩家侧 E2E。所有必需检查在 PR 最终提交上通过后才允许合并。
- main 阶段：仅对镜像构建输入发生变化的 Lab 自动构建正式镜像、启动并检查 Healthcheck、推送 GHCR、记录正式版本和 Digest。main 不重复运行玩家侧 E2E，也不重复执行 Flag/Quiz/Challenge 一致性检查。
- PR 测试镜像与 main 正式镜像可以是不同 Digest；两者必须来自同一已合并源码和一致的构建配置。main 允许重新 Docker Build，不采用候选镜像提升机制。
- 新 Lab 首次正式镜像版本为 `v1.0.0`；已有 Lab 根据该 Lab 已发布的最高正式版本自动递增。Flag Manifest 版本独立管理，镜像升级不自动轮换 Flag。
- 正式发布由合并 main 后的路径过滤工作流自动触发。禁止将人工选择 Lab 目录或人工填写版本号作为常规发布入口；人工仅可重跑失败工作流，不得绕过 PR 验收或覆盖已发布版本。
- 只有 Dockerfile、镜像内源码、依赖、初始化逻辑或其他实际进入镜像的构建输入变化才构建镜像。仅 Challenge 文案、Quiz/Hint、测试脚本、Catalog、文档或不进入镜像的 CI 配置变化不构建镜像。
- 不得按 Lab slug 设置永久排除名单。所有 Lab 使用同一发布门禁；真实阻断只影响对应 Lab，并记录具体原因和解除条件。
- 正式版本标签不可变，部署不得依赖 `latest`。保留旧版本以供回滚。不得因 CI 架构调整而重新审查已完成 Lab 或无差别重跑历史 E2E。
- **唯一镜像清单**：所有直接位于 `labs/<slug>/Dockerfile` 的靶机统一登记在 `catalog/lab-images.json`，一台 Lab 一条记录；该文件必须与实际 Dockerfile 清单一一对应。镜像版本、Digest、Git SHA、发布证据、历史版本和迁移状态只在此处维护。
- `catalog/web-curriculum.json` 只维护 Web 课程、技能和 E2E 证据，不得再作为通用镜像发布数据库；非 Web Lab 同样必须进入 `catalog/lab-images.json`。
