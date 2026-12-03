# Lab Production Playbook — 新靶机制作规范

> **唯一用途**：指导 AI 从零制作一台新的 trytopwn Lab，或继续制作一台**尚未完成**的 Lab，直到仓库交付。**不约束已经完成靶机的历史反查、批量质量审计或旧 Challenge 逐题重写**；这些任务独立安排，不得因为阅读本规范而自动启动。
>
> **执行入口**：[AGENTS.md](../AGENTS.md)。玩家题面的文字和字段规则：[CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md)。分类与 Tag：[CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md)。平台解析语法以 [AttackBox 内容编写指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 和实际代码为准。课程选题参考 [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md)，不要把其中的历史状态当成当前事实。

**路径及 Quiz 格式**另核对 [CHALLENGE_AUTHORING_STANDARD.md](CHALLENGE_AUTHORING_STANDARD.md) 中平台导入目录合约；新 Lab 的 `summary`、`quiz.title`/`prompt`、Tag 与 Writeup 规范以 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) 为准。新题不填写 `hint` 字段。

## Challenge 编写规范与提示词

玩家题面与 Writeup 的完整规范已集中到 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md)。尤其是 [Writeup：原理驱动的技术教学文章](CHALLENGE_AUTHORING.md#4-writeup-原理驱动的技术教学文章)，要求说明相关概念、漏洞根因、每个关键操作为什么有效、实测证据及修复机制，并采用专业技术书籍的叙述风格。本段保留原有外部文档的章节入口，不在此重复维护写作规则。

## 0. 每次启动制作任务

- 只处理用户指定或当前排期中的**一台** Lab；先查看 `main` 实际代码、已有分支/PR、`catalog/web-curriculum.json` 和现有 CI，避免重复做已完成部分。
- 记录本次交付边界：Lab slug、预期运行环境、参考来源、拟考察知识点、需要支持的普通业务、暂定 Challenge/Quiz/Flag 阶段。这里只是**制作计划**，不是最终玩家题面。
- 当前容器靶机以 Linux Docker 为主；资源、镜像构建和健康检查须符合仓库现有约束。Windows 等其他环境不自行假设现有发布链已支持。
- 按本次已确定的目标制作**一台 Lab**，明确当前需要的应用、业务和攻击范围；不要自行扩大选题或增加与目标无关的功能。

## 1. 确认参考证据与真实实现（制作门 G1）

“源码真实”有两层不同含义，禁止混淆：

1. **当前真实实现**：仓库中实际运行的源码、模板、依赖、数据库、Dockerfile、初始化脚本和配置。它们可以由 AI 编写；必须检查代码和运行表现，不能只信 README、生成说明或 Writeup。
2. **外部参考证据**：原版开源项目及固定版本、公开截图、官方文档、可信 Writeup、实际可观察的业务行为。能直接复用开源项目时优先复用并保留许可信息；拿不到原版源码时，允许据证据重建正常前后端，记录重建范围及差异。

**真实性底线**：

- 声称复现某个真实产品 CVE / 已知漏洞时，必须使用真实受影响组件/版本及其实际漏洞机制；不能把判断 payload 字符串、硬编码执行结果、假接口或测试后门包装成“真实漏洞”。
- 自主设计的训练漏洞允许存在于真实运行的业务代码中，但必须如实标注为自主训练场景，不能冒称第三方产品 CVE。
- 不要求页面图片、排版与原版完全相同；重点是目标应用的业务功能、服务关系、漏洞形成条件及可复现性。
- 本门输出：参考链接/版本、复用或 AI 自编组件清单、已知无法确认之处、拟实现的正常业务功能；**没有来源证据的事实不得写成已核实**。

## 2. 先实现普通 Web 应用，再考虑出题（制作门 G2）

**目标**：玩家进入后能像浏览普通网站那样探索，漏洞点不能因为“只有一个页面或按钮能用”而被直接暴露。

### A. 合理的业务完整性

- 查看参考应用真正具有的公开首页、导航、内容页、搜索、用户注册/登录、账号管理、表单、上传/下载、管理员功能等；**只实现原有或当前自编业务实际宣称提供的功能**，不强迫所有 Lab 都有这些栏目。
- 页面/链接/API/数据要成闭环：例如搜索确实能筛选数据，表单提交确实保存或返回合理的处理结果，登录拥有正常会话状态；单纯 200、静态成功提示、空列表和空壳页面不是通过。
- 保留合理的普通数据、权限检查、错误反馈与导航连通性；不要仅制作预期利用链上的页面、数据库字段或 API。
- 可以复用上游源码、模板和图片资源；无法复用时可 AI 自己实现普通业务，需有真实后端/持久化行为，不把 UI 截图冒充站点。
- 对原网站确实不提供的非关键入口，可改为不可交互的文字/禁用状态，或 `href="#"` 并拦截点击、避免跳转；不要留下误导性的可点击 404 或空白页。**重要或确实存在的业务功能不能靠禁用蒙混过关**。
- 不为混淆玩家而制造无意义的虚假功能、虚假数据流或几十个空页面。真实网站本来简单，就保持简单。

### B. 普通路径验收表（必须记录在 Lab README）

至少从玩家可见的页面、链接、按钮、表单整理以下结构，不要求逐字复制本表：

| 来源页面/控件 | 页面路由或 API | 预期正常行为 | 实际验证 | 结论 |
|---|---|---|---|---|
| 首页导航 / 搜索 / 登录等 | HTTP 路径或动作 | 能浏览、提交或正确拒绝 | 实际请求结果、状态与业务数据 | PASS / FIXED / DEFERRED |

- 优先检查：主页加载、静态资源、导航与内链、主要详情页、核心表单、正常数据读取/保存、身份状态与合理错误响应。
- `401/403` 等权限拒绝和真实的资源 `404` 可以是**正确业务行为**；误导性死链接、无理由 `404`、一直空白或假成功不可以。
- 用实际浏览器/HTTP 请求检查代表性正常流程；从客户端可见入口反查服务器路由，不能只凭“路由函数存在”认定前端可用。
- **玩家视角复核**：从公开入口开始，不先看漏洞 Writeup。若普通链接几乎全无效、只有攻击页面可以交互，先补功能再继续。
- 本门未通过时：修当前 Lab 的前后端，不通过改 Challenge 话术来掩盖问题；不得把未测功能写成已验证。

## 3. 实现真实考核机制与 Flag（制作门 G3）

- 在已能正常使用的业务中实现预期漏洞，保持其真实条件、受影响依赖、服务身份和权限边界；不为测题添加独立的“读取 Flag”后门。
- 一个 Lab 可以有多个 Challenge，一个 Challenge 也可以包含多个 Quiz；每一阶段的 Flag/学习目标对应**真实存在的业务对象或权限边界**，不强制 Web→SSH→Root，也不限制只有两枚 Flag。**Challenge slug 与显示名称独立于 Lab slug**：多道不同名称的 Challenge 可以分别存于 `challenges/<challenge-slug>/<自定义显示名>.md`，并通过相同的 YAML `lab` 字段共用靶机。新目录平铺，不按 Web/类别/Lab 再增加中间层级。
- **允许同 Lab 渐进式 Challenge 重复使用 Flag**：例如 Lab 有 F1–F6 六枚 Flag，C1 考察 F1，C2 考察 F1+F2，依次到 C6 考察 F1–F6。总计六个独立取旗阶段，而不是因为 Flag 在多个 Quiz 中重复出现就把它们视为新的 Flag、要求生成新答案或重复测试 21 次。复用 Flag 时各 `quiz.answer` 必须使用同一版本值。
- Flag 允许在数据库记录、页面/受保护接口、浏览器会话、配置或合理的文件位置；选择与实际漏洞一致的位置，不把所有题变成读取 `user.txt`、`root.txt`。
- **PR 阶段固定 Flag**：在 PR 准备/测试阶段由该 Lab 的脚本或 CI 生成/复用版本化 Manifest，按真实目标结构写入镜像构建上下文或初始化数据，并同步精确值到全部相关 Challenge 的 `quiz.answer`。Manifest、种子/初始化数据和 Challenge 答案必须作为同一 PR 的交付内容，并在最终待合并提交上通过检查。相同版本重建与重启不变，升级版本才允许按发布策略旋转；合并后 `main` 镜像发布流程不得重新生成、检查或同步 Flag。
- **允许先生成最小 Challenge 草稿供 PR 验收使用**：此时只需确定 `lab`、阶段 `kind/title`、`quiz.answer` 等绑定关系；完整 `summary`、正文、`prompt`、Tag 及 Writeup 在 G5 按已实现的实际业务定稿。这样可以先完成 Flag 与 Challenge 的数据绑定，再在最终 PR 中验证。
- 运行期不由 Worker 注入/生成 Flag；不要修改 Flag 而忘记同步答案。不要打印或在 CI 日志里展示完整 Flag。
- 对每个阶段记录：预期获取目标、涉及的真实组件、入口、实际漏洞/权限边界、Flag 对应位置、初始化方式、版本 Manifest 与 Challenge 绑定关系，以及已执行的验证证据。不要把工程检查描述成玩家侧利用，也不要把未实际验证的结果写成事实。

## 4. PR 工程 CI 与 Flag 一致性验收（制作门 G4）

**合并门禁以 PR 最终提交上的工程检查和 Flag 数据一致性为准。** 每台 Lab 的 Flag 数量、存储位置、初始化方式和测试方法都可以不同；不强制统一 Flag 生成器、攻击脚本或完整攻击链 E2E 模板。

### A. Flag 与 Challenge 同步（必须通过）

- 在 PR 准备/测试阶段生成或复用版本化 Manifest；按靶机实际设计将 Flag 写入镜像构建上下文、数据库种子、配置或其他初始化数据。
- 将同一版本的精确 Flag 同步到所有相关 Challenge 的 `quiz.answer`。一枚 Flag 被多个 Challenge/Quiz 复用时，答案必须完全一致。
- Manifest、靶机初始化数据、Challenge 答案和必要的生成脚本必须随 PR 提交；最终待合并提交必须验证它们相互一致。若 CI 自动生成或同步文件并推送回 PR 分支，必须让更新后的最终提交重新运行检查，不能合并未经验证的自动提交。
- 相同版本重复生成、重建和重启不得改变 Flag；需要旋转时使用新版本，不能覆盖已发布版本。
- 不由 Worker 在运行时生成或注入 Flag；CI 日志不得输出完整 Flag。
- **合并到 `main` 后，镜像构建/发布工作流不再生成、检查或同步 Flag，也不修改 Challenge。** 它只消费 PR 已验收并合入的仓库内容。

### B. 工程 CI（PR 必须通过）

- 构建本次 Lab 的 Docker 镜像，启动容器，确认进程正常、Healthcheck 通过、预期端口可用、关键页面/API/路径可达。
- 按该 Lab 的真实存储方式检查 Flag 已正确写入初始化数据，Manifest、靶机种子/初始化数据与所有相关 Challenge `quiz.answer` 精确一致。
- 对玩家可见的普通业务执行必要的代表性 smoke 检查，包括关键页面、表单、正常状态变化和合理的错误响应；不能只用首页 HTTP 200 代替业务检查。
- 每台 Lab 可以维护自己的测试脚本和检查逻辑；不同 Flag 布局不需要抽象成统一模板。公共 CI 只统一执行入口、超时、日志和清理等通用工程约束。
- 可以使用容器内命令、数据库查询或文件检查验证初始化、Flag 写入、权限和服务状态；这些属于工程检查，不得冒充真实漏洞利用或玩家侧取旗证明。
- 只运行本次 PR 涉及的 Lab 与相关内容检查，不触发无关靶机的全量构建。

### C. 合并与发布判定

- **PR 合并前**：最终提交上的工程 CI 必须通过；Manifest、靶机初始化数据和 Challenge 答案必须一致；关键业务路径和服务状态必须符合该 Lab 的验收要求。
- 完整攻击链 E2E 或独立漏洞利用测试可以按 Lab 需要单独保留，作为补充验证；它们不构成所有 Lab 的统一常规合并门禁。实际执行过的测试如实记录，未执行不得标记为 PASS。
- `catalog/web-curriculum.json` 中的 `implemented_skills`、`validated_skills`、`lab_ci_status`、`e2e_ci_status` 按真实验证范围填写。没有运行真实利用 E2E 时，不得把 `e2e_ci_status` 标记为通过。
- CI 失败时阅读 Job/日志，修复真实实现或测试前提后再跑；不得通过删除正常业务、降低断言或增加测试后门伪造 PASS。
- **合并后**：`main` 的镜像工作流只识别发生变化的 Lab，构建镜像并推送 GHCR；不重复执行 Flag/Challenge 校验，不生成或改写 Flag/Challenge。检查镜像发布结果即可，不把“已合并”直接等同于“已发布”。
- Worker 部署和生产网络不属于本流程范围。
 
## 5. Web 正常功能就绪后，正式编写 Challenge（制作门 G5）

- 在 G2 的正常业务检查完成、G3 的真实考核目标/Flag 关系明确、G4 的**PR 工程 CI 与 Flag/Challenge 一致性检查**通过后，才**定稿**玩家看到的 Challenge 内容。G3 为 Flag 同步预先创建的最小 Challenge 草稿不是已完成题面；G5 改动相关文件后须在 G6 确认最终提交对应的检查仍有效。
- 依据 [Challenge 编写规范](CHALLENGE_AUTHORING.md)，逐个确定 `summary`、正文、`quiz.title`、`quiz.prompt`、`category`、`tags`；**新题不填写 hint**，不要把整个 Lab 的所有技能强加给每一道专项题。
- 玩家应能知道**目标是什么**和**从哪里进入正常业务**，但不应直接得到漏洞类型、参数、隐藏后台、凭据或利用路径。必要的 hosts 修改必须说明，隐藏枚举成果不能剧透。正文不强制「场景／任务／考察方向／提示」等章节模板，不为重复 Tag 的技术知识点增设固定说明段落。
- **先写 Lab 的唯一母稿，再派生 Challenge Writeup**：按 [Lab Writeup 母稿与提取规范](LAB_WRITEUP_STANDARD.md) 编写 `labs/<slug>/writeup.md`；每枚 Flag 为一个稳定标记的阶段，依次写目标与前置条件、侦察证据、实际利用过程和 Flag 验证记录、**紧随其后的原理/根因解释**、针对性修复，再进入下一阶段。采用专业技术书籍的自然叙述，不把未验证的推断写成实际结果。
- 在 `labs/<slug>/writeup-challenges.json` 中用各自的 **Challenge slug** 配置要包含的阶段。运行 `python3 scripts/sync_challenge_writeups.py --lab <slug>`，从母稿按原文截取公共说明与所选阶段，生成各平铺 Challenge 目录的 `writeup.md`。**不要分别让 AI 重写多份题解**；修改母稿后重新生成并用 `--check` 校验。此步骤不代替 PR 阶段的 Flag/Manifest/Challenge 一致性检查。
- 确认 Quiz 标题、阶段身份、答案、Flag 版本和绑定 Lab 一致；不要擅自重新生成 Flag 来修正文案。任何 Flag/答案修改都必须回到 PR 准备与测试阶段重新验证，并随同一 PR 合入。

## 6. 文档、提交、发布（制作门 G6）

同一 Lab 交付时检查这些位置，不新增第二份重复状态台账：

| 位置 | 本次需写入的内容 |
|---|---|
| `labs/<slug>/README.md` | 来源/AI 自编范围、真实组件版本、Web 普通路由/交互验收表、已知偏差、Docker 资源及当前证据 |
| `labs/<slug>/writeup.md`（新 Lab 必须） | **唯一题解母稿**：按 Flag 阶段依次写出利用/取旗及紧随其后的原理和修复；标记格式见 [Lab Writeup 规范](LAB_WRITEUP_STANDARD.md) |
| `challenges/<challenge-slug>/<自定义显示名称>.md` | **平铺的独立 Challenge**：目录名为唯一 Challenge slug，文件名为自由命名的显示名称，通过 YAML `lab` 关联靶机；保存题面、分类、Tag、Quiz 与 CI 同步答案 |
| `labs/<slug>/writeup-challenges.json` | 各 Challenge slug 到所需 Flag 阶段的映射（包括复用的前置阶段）；按母稿顺序生成 |
| `challenges/<challenge-slug>/writeup.md` | 从 Lab 母稿**自动截取**的官方题解：只含该题选择的公共说明和阶段，不能手动另写独立版本 |
| `catalog/web-curriculum.json` | 当前 Lab/Challenge 关系、技能覆盖、CI 实证与未完成范围 |
| `.github/workflows/` | 当前 Lab 的 PR 工程检查、该 Lab 需要的专属测试、Flag/Quiz 一致性；`main` 镜像工作流只负责构建和发布 |
| `docs/LAB_SKILL_COVERAGE.md`、`docs/EXISTING_WEB_LAB_INVENTORY.md` | 用 `python3 scripts/generate_lab_skill_coverage.py` 自动生成；不要手动改统计区 |

- 在针对这台 Lab 的独立分支/PR 提交；Review diff 不应夹带无关机器、旧 Challenge 批量审稿或 Worker 部署。每台采用母稿流程的新 Lab 在 PR CI 中执行 `python3 scripts/sync_challenge_writeups.py --lab <slug> --check`，避免派生文件与母稿分叉。此文档校验不替代 Flag/Manifest/Challenge 一致性检查，也不代表已执行真实利用。
- **合并前必须核实最终 PR 提交上的工程 CI、Flag Manifest、靶机初始化数据和全部相关 Challenge `quiz.answer` 一致性检查均通过**，记录工作流、提交 SHA、必要的业务路径与 Flag 写入验证结果。完整攻击链 E2E 如有执行，作为补充证据单独记录，不作为所有 Lab 的统一合并门禁。合并后检查 `main` 的镜像构建/发布工作流是否成功产出 GHCR 镜像；main 不再重复 Flag 校验或同步。
- 本仓库制作完成后，Worker 的上线部署和生产网络由用户自行处理，不作为本流程阻塞项。
- 若关键业务功能缺失、Flag/Manifest/Quiz 不一致、Flag 未正确写入初始化数据或工程 CI 失败，则修复并在 PR 最终提交上重跑；在通过前不得标记完成或合并。真实利用测试如被单独执行且失败，应如实记录并修复，不得伪称通过。

## 7. AI 最终汇报格式

只针对当前新 Lab，简短报告：

1. **实现**：原版复用 / AI 重建的范围，Web 主要正常功能，真正考察的技术。
2. **验证**：G2 路由/业务核查、PR 构建/启动/健康/端口/关键路径检查、Flag 初始化与 Manifest/Quiz 对应；如有补充利用测试，单独列出实际结果和未验证项。
3. **交付**：新增或更新的 Challenge 数量、各阶段 Flag/Tag/Writeup、catalog 与自动生成报告。
4. **GitHub**：分支、PR、当前 commit、是否合并到 `main`、镜像是否实际发布。
5. **阻碍**：必须由用户决定的产品设计问题、尚未解决的真实缺陷。不要要求用户逐台手工重新测试。

**执行原则**：每一制作门应有具体可见的成果或验证记录。不能因为 README 写了“完成”、CI 只返回 200，或初始化数据未实际写入，就把 Lab 标记为验收通过；同时也不把完整攻击链 E2E 强制加入所有 Lab 的常规 PR 门禁。
