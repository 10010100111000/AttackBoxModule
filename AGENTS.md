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
- Writeup：docs/LAB_WRITEUP_STANDARD.md
- 平台实际支持的 Markdown 字段：AttackBox content authoring 与 AttackBox 当前解析器/测试。

冲突处理：用户本轮明确要求 > 平台实际解析器和发布行为 > 本文件 > Lab Production Playbook > 各专项规范 > 历史计划/报告。发现影响正确性、数据安全、漏洞真实性或发布的冲突时，先核实，不猜测。

## 不可违反的制作原则

1. 先设计真实业务，再设计漏洞和题目。先确认业务对象、用户角色、权限关系、数据模型和正常状态流转；不得先写利用链再拼空壳网站。
2. 数据库必须有符合业务的初始数据。每台 Lab 明确哪些表/集合必须预置、哪些允许为空、数据数量/关系和生成方式。全新启动后验证实际 Seed；不能把 Migration 成功、表存在或 API 返回 200 当作数据完整。
3. 业务必须真实可用。页面、API、搜索、表单、身份状态、角色权限和数据关系形成闭环。不得用静态成功响应、假 API、空列表或仅为攻击链服务的孤立记录冒充完整业务。
4. 漏洞必须真实。使用真实组件/版本和真实漏洞机制；自主训练漏洞必须如实说明，不冒称 CVE。不得添加只供测试的后门或伪造攻击结果。
5. Flag 位置由真实漏洞和业务决定，不限定为文件；可以位于数据库、受保护 API、授权后的前端页面/状态、会话/缓存或文件等业务对象。必须从预期玩家路径取得，版本稳定，并与 Manifest/Quiz 一致；禁止公开静态资源、未授权页面或测试通道提前泄露。
6. 每道 Challenge 都必须有独立的学习范围和练习起点，不依赖其他 Challenge 的完成进度、账户、凭据、Shell、Session、Token、数据库状态或其他运行时成果。同一 Challenge 内可以自然复用本题前面取得的成果；不同 Challenge 可以复用同一枚真实 Flag，但不能共享玩家进度。正文、Summary、Quiz、Hint 和 Writeup 不得出现“继续上一题/上一阶段”“取得前一题凭据或 Shell 后”等跨题前提。练习起点由平台实际提供的环境、原靶机真实内容和本题学习目标决定；不得强制 User/Root 题型、默认 SSH/Shell/凭据，或要求每道题重复整台机器的攻击链。
7. Challenge 题面按真实学习目标决定披露范围：综合题通常保留黑盒侦察；Web 等专项题如果不考察入口发现，可以直接提供必要应用入口。不得把 Web/User/Root 变成固定题型模板，不得为凑齐题型添加原靶机不存在的服务、业务、账户或攻击阶段。
8. 玩家可见内容必须达到可发布质量。自然简体中文；Summary、正文、Quiz、Hint 分工明确；只保留必要的技术英文；不写平台已经展示的 IP/启动方式/默认端口等无关说明，不凑题，不猜答案，不泄露解法。
9. 测试必须证明真实初始状态和真实玩家路径。工程检查与玩家侧 E2E 分开。测试不得先创建/补齐本应由正式 Seed 提供的数据，再用这些数据证明靶机初始状态正确。
10. 不得用文档代替验证。README、计划、测试名称和 Agent 自述都不是证据。只报告实际执行且可追溯到当前提交/镜像的结果。

## 仓库整洁约束

- 不为每台 Lab 默认生成 research.md、implementation.md、validation.md、review.md 或其他过程报告。
- 常规运行事实放在 labs/<slug>/README.md；机器状态、技能映射和 CI 证据维护在 catalog/web-curriculum.json；技能定义维护在 catalog/web-competencies.json。
- 只有存在长期复用价值、无法合理放入 README/catalog 的独特技术资料时，才新增研究文档；不要复制已有计划、catalog、CI 日志或审查结论。
- 不创建后审查提示词、审计记录页、人工签字表或第二份靶机清单。已完成 Lab 的清单和技能映射是正式产品数据，应维护现有来源，不另建重复统计。

## 完成定义

Lab 只有在最终 PR 提交上完成真实业务、数据库初始数据、权限边界、容器启动/重启、Flag/Manifest/Quiz 一致性、玩家侧 E2E、Challenge 与 Writeup、必要的浏览器体验和发布产物核对后，才能声明完成。任何未验证项必须明确列出；不得以缩小测试范围、删业务、放宽断言或补造测试数据来制造 PASS。
