# Lab Production Playbook

**Purpose:** durable handoff for continuing the existing trytopwn Labs one at a time. Read this file before acting on any request such as “下一台靶机” or “继续”.

## 1. Source of truth and current position

- Repository: `10010100111000/AttackBoxModule`
- Work only from the current `main` inventory. Do not start a new Lab while existing main-branch Labs remain in the agreed queue.
- `catalog/web-curriculum.json` is the structured source of truth for Lab state, E2E status, workflow path, evidence URL and commit SHA.
- `docs/EXISTING_WEB_LAB_INVENTORY.md` is the human-readable inventory and next-Lab queue.
- `docs/WEB_LAB_DESIGN.md` is the broader Web curriculum and design plan.
- `docs/CHALLENGE_TAXONOMY.md` defines the extensible Challenge categories and Tag rules.
- `docs/CHALLENGE_AUTHORING_STANDARD.md` defines the importer path contract, no-hint quiz style, and per-Challenge official writeup layout.
- `catalog/web-competencies.json` is the canonical skill taxonomy.
- This playbook defines the execution procedure and user constraints.

### Current status and handoff

Use the research catalogues as the starting point for choosing and designing new Labs: [WEB_MACHINE_CANDIDATE_CATALOG.md](WEB_MACHINE_CANDIDATE_CATALOG.md), [HTB_PG_LINUX_MASTER_INDEX.md](HTB_PG_LINUX_MASTER_INDEX.md), [WEB_RESEARCH_LOG.md](WEB_RESEARCH_LOG.md) and component/combination studies. Do not duplicate a fixed completed-Lab count or current release list here. For current status and deduplication use [catalog/web-curriculum.json](../catalog/web-curriculum.json), the [generated inventory](EXISTING_WEB_LAB_INVENTORY.md), and the latest GitHub Actions run.

A previous commit's success is historical evidence, not a current result. Only advertise the **currently active Challenge objectives**; if a Root stage is deferred, keep it out of the active Challenge tree and describe the limitation in that Lab's README. Conversor is already in main; its Docker delivery is being narrowed to Web/User in PR #122.


The candidate shortlist is frozen. Work one standalone machine at a time. A Lab must preserve one upstream machine's application and attack path. Multiple Challenges may be split from distinct objectives already present in that same machine, but do not combine separate upstream machines or add artificial stages. Only after several independent reproductions have been completed and measured may consolidation be discussed.

## 2. Non-negotiable user requirements

1. Work **one Lab at a time**. Do not batch several Labs; long sessions may be interrupted.
2. Prioritize Labs already present on `main`; do not invent or add unrelated new Labs.
3. Preserve real affected components and versions. No simulated vulnerable endpoints, fake interfaces, mock command execution, test backdoors or fabricated privilege-escalation chains.
4. If the original vulnerability cannot be reproduced with a real affected version/component, stop and explain the gap. Do not claim completion.
5. Follow the player's natural path: reconnaissance → normal browsing → observe requests/responses → discover clues → identify the component/version → exploit → retrieve the intended Flag. The player-facing Challenge must not reveal the vulnerability location or payload.
6. Reuse an existing front end or upstream project where appropriate; do not needlessly rebuild a page that already exists. Keep backend behavior faithful to the intended source.
7. Keep the scope appropriate to this platform: Linux Docker Labs. No Windows Labs, nested containers, container escape or host compromise. Do not force SSH/root stages onto a Web-only Lab.
8. Use Flag count according to each Challenge's intended objective. A Web-only Challenge normally has one Web Flag; only add a Root Flag to a Challenge that genuinely tests a real Linux privilege-escalation stage. Multiple Challenges may reuse the same Lab image and may each have their own Flag.
9. Keep images small: multi-stage builds where useful, minimal runtime packages, remove caches/build tools, use a non-root runtime user, healthchecks and resource limits.
10. Include a clear `README.md` and a discovery-led `writeup.md` for the Lab. Keep filenames compatible with the existing AttackBox parser; use simple names without spaces.
11. Do not ask the user to manually verify the Lab. PR checks should verify the active learning objectives without pretending deferred or untested stages have passed.
12. Keep this workflow limited to repository-side Lab implementation, documentation and CI. Platform deployment and runtime operations are outside this task.

### Web application fidelity (mandatory for new builds and existing Lab reviews)

**“核对真实源码”不等于必须取得原 HTB/OffSec 题目的未公开源码。** 对 trytopwn 的 AI 辅助制作靶机，应当同时检查以下三个来源：

1. **当前真正运行的实现**：仓库中的 AI 编写或人工编写的前端、后端、路由、模板、数据库、Dockerfile 和配置。这是判断“现在到底实现了什么”的第一手证据，不能只看 README、自述或预期攻击链。
2. **参考依据**：可获得的上游开源项目、正式版本、原始网页截图、可信 Writeup 与公开行为。上游源码存在时优先复用并固定版本；不存在时允许基于证据独立重建，注明哪些部分是自编、哪些来自开源项目、哪些是合理近似，不能冒称原版源码。
3. **实际运行结果**：用浏览器/HTTP 客户端验证页面、表单、登录、持久化、服务响应和真正的漏洞行为。源码中“定义了路由”不代表从玩家入口真的可以使用。

允许 AI 自己编写正常业务、前端和整合代码；**AI 编写不等于假漏洞**。但不能用仅匹配某种 payload 的伪接口、静态成功提示或模拟执行结果冒充真实软件漏洞。声称复现某个 CVE 时，应使用对应真实受影响组件/版本及其原生漏洞机制；自主设计的训练漏洞必须如实标注，不冒称第三方 CVE。

**Web 站点的普通业务完整性是 Challenge 定稿前的验收条件，不是写完题面后的美化工作：**

- 先检查公开主页、正常导航、常用次级页面、登录/注册/账户、内容列表与详情、搜索/筛选、表单提交、上传/下载、静态资源以及授权访问后的功能（仅检查站点实际宣称提供的部分）。从用户可见链接、按钮、JS 跳转和表单反查前后端路由，不以漏洞利用所必需的路径为唯一检查范围。
- 按现有站点的真实页面与功能制作**简短的路由/交互核查表**，至少记录「入口或控件 → 目标路由/API → 预期正常行为 → 已验证结果 → 状态」。记录的范围以可见和正常可发现的页面为准，**不要求为了增加难度而发明不存在的业务**。
- **正常功能要有真实前后端闭环**：例如搜索返回匹配的数据、登录建立正常会话、表单确实保存/提交、列表可以查看详情；不能只是按钮可点、页面返回 200 或假成功消息。
- **未实现的导航应收敛为明确不可用的状态**：不让它随意跳到 404、空页面、漏洞端点或不存在的外站。确认原来确实无需实现时，使用 `href="#"` 并阻止跳转、附加禁用语义（例如 `aria-disabled="true"`），或移除误导性可点击状态；**原本重要的真实功能不能靠禁用代替实现**。正常的权限不足响应 401/403 与真实不存在的资源 404 不视为缺陷。
- **玩家视角复核攻击面是否被过度简化**：从首页正常浏览，不预先知道 Writeup；如果绝大多数链接无效、仅漏洞页面能交互、URL/按钮直接暴露测试/攻击目的，或流程只有唯一明显入口，先修复确实缺失的业务表面，再整理 Challenge；不能靠给题面增加烟雾、虚构路径或隐藏真实入口来补救。
- 保留原本确实简单、稀疏的产品形态；若上游网站本来只有几项功能，不应为了“看起来复杂”而凭空增加大量页面。图片、文案与页面素材不要求逐像素复刻，但导航与正常交互必须可信。
- 每台 Lab 的 `README.md` 在已有 **Web application fidelity** 部分记录：源码来源和自编范围、前后端技术、可见功能与路由表、真实运行验证、已知偏差和有意识禁用的入口；**不要把待修复缺陷描述为已完成**。

**工程验收顺序**：构建/启动/健康 → 公开站点正常页面、链接与资源 → 代表性表单和非攻击业务操作（包括错误输入）→ 预期漏洞和 Flag/Quiz 一致性 → 玩家视角完整性复核 → 正式定稿 Challenge/Writeup。CI 常规检查应包含代表性正常路径、关键链接状态和实际业务结果，避免只测漏洞链；不强制把进攻性完整 E2E 加入每个 PR 的门禁，只有真正执行过才能声称 E2E 通过。

**旧靶机排查**：从最早的待审核 Challenge 开始，顺着 `lab` 找到运行实现；如果是 Web 正常功能不完整，先修复对应 Lab 再修改玩家题面。一次只处理一台关联 Lab，别为无关的视觉微差、原图不一致或已经完整的上游项目无谓重写。已公开的 Challenge/Flag 关系和历史 CI 结果均须保留。

### Challenge and Lab reuse

A **Challenge is a learning/assessment unit; a Lab is the reusable runtime environment**. They are not one-to-one.

- One Lab image/container may serve multiple Challenge Markdown files. Each Challenge links to the Lab through its `lab: <slug>` front matter.
- Each Challenge should test a defined subset of skills and have its own objective and Flag answer(s). Different Challenges may use different Flags, or intentionally reuse a Flag when the learning design is cumulative.
- A Challenge may combine several skills when the intended exercise is an integrated path. A separate focused Challenge may reuse the same Lab to isolate one part of that path.
- Do not create another Docker image, copy of the vulnerable application, or near-duplicate Lab merely because a new Challenge targets a different skill.
- Keep the Lab README and technical implementation evidence at the Lab level; keep learner-facing objectives and hints in each Challenge file. A Lab-level writeup may cover the full chain and link the relevant focused Challenges.

CI should build the Lab image once and verify normal services and Flag consistency against that same image where practical. If an independent E2E is explicitly run, use **one fresh instance** and check the exact Flag(s) for the selected objective(s). Do not launch a second full instance merely to prove Flag randomness or isolation; only add multi-instance tests when the specific vulnerability or isolation requirement genuinely needs them.

### Challenge 编写规范与提示词

本节是 **AttackBoxModule 新 Lab、现有 Challenge 审核与后续交接的玩家视角内容标准**。Markdown 的字段、目录、导入规则和阶段身份以 [AttackBox 平台内容编写指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 和实际解析器为准；主分类与 Tag 术语以 [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) 为准。不得为了统一文案修改已验证的真实漏洞或 Flag 机制。

**区分新靶机制作与历史 Challenge 复核，两者的工作入口不同**：

1. **新靶机制作从 Lab 出发**：先调查来源、明确初步学习目标和可能的 Flag 阶段，再制作/复用真实组件和 Web 前后端；先完成普通页面/路由/表单的功能核查、玩家视角完整性检查和必要的漏洞/Flag 验证，然后**正式定稿每份 Challenge 的正文与 Quiz**。学习目标可以提前规划，但不能用提前写好的题面证明 Lab 已经完成。
2. **旧 Challenge 审核从 Challenge 出发**：按每份 Challenge 最早提交时间逐个看原文、Quiz 和题解，再通过 `lab: <slug>` 追查运行代码与正常功能。若发现 Web 路由/业务缺失，先修关联 Lab 的实际缺陷，再修题面；不能只改文案来遮掩缺失功能。
3. **同一 Lab 多份 Challenge 分别审稿**：按每份 Challenge 自己的目标决定标题、提示、标签和 Flag/Quiz 范围。综合题与专项题可以复用同一环境或 Flag，但不应把整个 Lab 的漏洞清单复制给每道题。

**各字段职责，禁止无意义重复**：

| 项目 | 必须传达什么 | 不应该出现什么 |
|---|---|---|
| `summary` | 独有、稍有悬念的业务故事与吸引力；与真实网站/服务相符 | 每台都写“检查网站寻找漏洞获取 Flag”；假造不存在的业务；直述全部攻击链 |
| 正文 | 平台的真实业务与玩家角色；公开入口、访问方式；一小句考察方向 | 默认套用 `## 场景` / `## 任务`；复述每道 Quiz；泄露隐藏入口、账号、参数、payload、Flag 精确存储位置 |
| `quiz.title` | **明确 Flag 的目标角色或业务区域**：例如服务账户、后台、内部数据、系统管理员；不公开隐藏绝对路径或漏洞位置。 | “Web Flag”“获取 Flag”等含糊标题；透露具体利用技术、请求参数或 payload |
| `quiz.prompt` | 清晰要求提交完整 Flag，可简述目标角色和必要授权范围；把个性化业务故事留在 summary/正文。 | 操作步骤、漏洞入口、命令、特定 payload 或多余教学文字 |
| `quiz.hint` | **本题库不填写该字段**；不要用技术提示替代真实业务背景。 | 漏洞入口、请求参数、payload、现成利用命令及暗示性的解题建议 |
| `writeup.md` | 完整技术路径及验证范围：正常浏览/服务探测、发现、利用、真实 Flag 取得、根因与修复 | 把题面当题解；复制其他 Challenge 的完整路径并假装本专项也考察这些步骤；把未验证阶段写成成功 |

**访问与难度**：

- Web-only Challenge 正文应说明**公开入口**，可用 `http://<靶机IP>/` 或真实端口；需要 hosts 时提供起始站点的必要域名与映射方式，**隐藏的二级域名/后台应由玩家发现**，不要提前列出。不能编造未配置的 URL/端口；新 Lab 优先使用平台自有或专门的测试域名，避免把第三方靶场原始域名作为长期方案。非 Web 题说明从目标 IP 开始服务调查即可，不替玩家列出枚举成果。
- 正文的**考察方向**保持一行左右，提示知识领域而非漏洞解法。例如“浏览器安全策略、网页内容安全与自动化审阅机制”。题目难度以真实所需的知识和推理深度判断，不单看漏洞数量。
- **Tag 根据本 Challenge 真正涉及的知识点选取，可多于三个**。解析器最多支持 8 个、每个 1–32 字符，不重复、优先行业标准英文名/缩写；按相关性排序，前 4 个会出现在挑战卡片上，详情展示全部。不要只放一个过泛标签，也不要堆砌无关实现组件、逐条攻击命令或直接揭露特殊漏洞条件。
- 允许**一个 Lab 多个 Challenge**、每份 Challenge 多个 Quiz；各自的 category、summary、考察范围和标签应独立审核。真实 Flag 可以来自业务数据库、页面、浏览器会话或文件，而非一律 `user.txt`、`root.txt`。
- 本仓库制作流程要求**每份已开放的 Challenge 同目录配备 `writeup.md`**（虽然平台解析器本身将其视为可选文件）。每份题解写清此 Challenge 的范围；Lab 级 README / writeup 保存完整实现和证据。无证据时注明未验证，而不是生成虚构攻击链。
- `quiz` 围栏必须位于 Markdown 顶层，使用三个反引号或三个波浪线，并将围栏语言标识写为 `quiz`；`kind: flag` 拼写必须正确。`prompt` 和 `answer` 必填。**既有发布阶段的 `title` 参与进度身份匹配**；已有进度时不得为了文案漂亮随意改名或删除阶段，必要变更须先核对平台进度迁移方案。正文、标签更新也不得擅自轮换 `quiz.answer`、更改 Flag 目标或 Lab 绑定；版本化 Flag 由 CI 生成并同步。

**可复制给后续制作者的提示词**

```text
你正在维护 trytopwn 的 AttackBoxModule 题库。先阅读 main 分支的
docs/LAB_PRODUCTION_PLAYBOOK.md（尤其是 Web application fidelity 与本节）、
docs/CHALLENGE_TAXONOMY.md，以及 AttackBox/docs/content-authoring.md。

第一步先判断本轮任务类型：
A. 新靶机制作/继续制作：从 Lab 实际实现开始，先做可用的普通业务 Web 应用；
   明确已有上游开源源码、可信 Writeup、AI 自编源码及各自证据。
   初步规划学习目标、Flag/Quiz 后，在正常页面/路由、业务交互和真实漏洞
   验证通过之前，不得宣布 Challenge 文案或 Lab 交付完成。
B. 已有 Challenge 审稿：按文件最初提交时间，一次检查一份 Challenge，
   再通过 lab 字段核实对应真实 Lab。发现站点功能缺失要先修 Web 前后端，
   不得只靠题面改写掩盖缺陷；同 Lab 的其他 Challenge 要独立检查。

具体执行：
1. 阅读当前 Web 前端/后端源码和运行配置，比较公开参考证据；识别原创重建、
   复用真实组件、已验证行为与尚未验证的推测，不要求上游必须公开原版源码。
2. 从玩家公开入口梳理可见导航、按钮、链接、表单、普通数据操作及目标路由/API；
   在 Lab README 的 Web application fidelity 中记录核查表与验证证据。
   不能只有漏洞路径有功能；应实现真实业务交互，对确实不该跳转的入口安全禁用，
   避免意外 404、空页面、假成功与过早暴露攻击入口。不要无意义扩充原本稀疏的站点。
3. 执行正常功能的构建/健康/路由与代表性业务检查，验证漏洞属于真实实现机制，
   核对 Flag 与各绑定 Challenge 答案一致；如未运行某项验证，明确列为未验证。
4. 再审定本份 Challenge 的 summary、正文、category、tags、lab 与 Quiz：
   summary 有辨识度，正文写业务背景/公开访问方式/一点考察方向；
   quiz.title 明确获取哪个业务区域或权限范围的 Flag，而不暴露精确路径；
   quiz.prompt 简洁描述提交目标，不泄露隐藏路径；不填写 hint 字段。
5. Tags 依当前 Challenge 实际知识点编写（至多 8 个），多个 Challenge 不能机械复制；
   同目录提供有证据的 writeup.md，完整技术细节只放题解不放玩家正文。
6. 保留已发布阶段身份、quiz.answer、kind、match、lab 关联和版本化 CI Flag 关系；
   只有在核实历史进度影响后才能调整已发布 quiz.title。
7. 一次只修改本份 Challenge 和确有必要的对应 Lab 文件；报告修复的实际功能缺口、
   运行过的验证、没有修复的已知问题及合并状态。不要声称未运行的测试已通过。

目标是让玩家通过正常探索发现漏洞，而不是一眼看出只有哪个按钮或页面能用。
不要因图片并非原图、站点原本简洁等无关差异进行过度重构。
```

**完成前逐项自检**：玩家从公开入口能顺利浏览正常功能吗？可见链接/按钮/表单是否存在无意义 404、空白或假响应？是否因为仅漏洞路径可用而让攻击点过于显眼？已核对当前实际运行的 AI/开源源码与参考证据吗？Quiz 是否只给目标而没有答案？`prompt` 是否清楚简短、不透露利用路径？Tag 是否覆盖真实学习目标且没有凑数？同 Lab 的别的 Challenge 有没有被误当成这题的目标？`writeup.md` 是否存在且没有编造？答案、阶段身份、CI 与文档是否一致？未验证的内容是否明确保留为未验证？

## 3. Required implementation workflow

### A. Inspect before editing

For the selected Lab, inspect:

- All current files and directory layout on `main`.
- Existing Dockerfile, base image, runtime user, exposed ports, healthcheck and resource use.
- Actual vulnerable application routes, database schema, dependencies and exact versions.
- Existing Challenge front matter, Flag count and answer format.
- Existing smoke/build workflows and catalog entry.
- Supplied PDFs, writeups and authoritative upstream source where relevant.

Do not assume the inventory summary is fully current. Read the actual running implementation (including AI-authored code), then compare it with whatever upstream source, public writeup, screenshots, or observed behavior is available. Original unpublished source is not a prerequisite. Keep the task limited to the selected Lab.

### B. Define the real objective

Write down, before implementation:

- The normal user-visible application flow.
- The actual vulnerable component and affected version.
- The exact input/request that reaches the vulnerable code.
- The intended attack chain and its boundaries.
- The OS identity of the vulnerable process.
- The exact Flag path(s), ownership and permissions.
- Explicitly excluded stages (for example SSH, container escape, Root or host access).

The Challenge should describe the scenario and objective, not give away the vulnerability, route, parameter, payload, credentials or exploit sequence.

### C. Implement the Lab and player materials

- Preserve genuine source components and versions; pin dependencies.
- Keep the original application behavior and visual assets where appropriate.
- Ensure the intended vulnerability is reachable through the normal exposed interface.
- Before finalizing any Challenge prose, exercise the visible normal Web routes, navigation links, forms and representative business state changes, record observed results in the Lab README, and fix confirmed missing functions or misleading navigation.
- Store the Flag at the natural target of the vulnerability: an existing database/business record, protected page/API response, application data, uploaded object or filesystem path as appropriate. Do not force every Flag into a local file. CI must bake the generated release value into the image at that location.
- Add a standalone `exploit.py` or equivalent independent player only when useful for the real intended route.
- Write a complete `writeup.md` that starts with reconnaissance and normal behavior, then explains discovery, exploitation, Flag retrieval, root cause and remediation.
- Do not put the answer or payload in the player-facing Challenge.

### D. CI-baked Flag and release consistency

The default trytopwn Flag model is **one versioned Flag set generated by CI, baked into the target image and synchronized to the bound Challenge**.

For each Lab release version:

- The CI/release generator creates cryptographically random Flag value(s) once for that version.
- Store the values in a versioned Manifest. Re-running or rebuilding the same version must reuse the same values; only a new release version may rotate them.
- During image build, place each Flag in the natural location required by the vulnerability and learning objective: database seed/business row, protected page data, application configuration, or a file when file access is actually the intended skill.
- Synchronize the exact same value(s) from that Manifest to every relevant Challenge `quiz.answer`. A focused Challenge may reuse the integrated Challenge's Flag when it intentionally tests the same stage.
- Build and publish the target image and Challenge metadata as one release unit. Do not independently hand-edit the image seed and Challenge answer.
- Container startup initializes services and imports the baked data; it must not generate a new Flag on every start. Restarting an instance or rebuilding the same release must preserve answer consistency.
- Mask generated Flag values in CI logs. Do not print secrets unnecessarily.
- The release workflow must build the target, validate startup/health and relevant normal functionality, and verify baked Flag/Challenge consistency before committing/publishing release artifacts. A separate historical or optional E2E result may be recorded only if actually performed.

Do not leave static placeholder answers such as `HTB{replace_this...}` in a completed Challenge.

### E. Stage-based real Flag accessibility tests (required for active Flags)

**Every active Challenge Flag must be proven retrievable through the actual player-facing mechanism**, not merely verified to exist in a file, database, image layer, or release manifest. Repeat only the **current stage**, not the entire 0-to-root sequence for every Flag.

1. Build/start one authentic target, then use a separate, disposable and unprivileged network client.
2. Compare each *actually retrieved* Flag with the immutable version manifest, baked target answer, and all Challenges reusing that Flag.
3. Begin each stage at its documented prerequisite: a SQLi Flag stage starts with HTTP access and must exercise the real SQLi query to extract the Flag from the application database; a file disclosure Flag must be read through the real disclosure route; an SSH/User stage may start with already-known credentials; a Linux Root stage may start at a verified user foothold. Earlier recon/exploits need not be repeated.
4. **Never skip the vulnerability or privilege boundary of the Flag being tested.** Do not replace SQLi with direct database access, RCE with `docker exec`, root escalation with target-container root access, or an authorized UI read with a test-only API endpoint. Stage setup may pre-provide earlier-stage credentials or other legitimately obtained foothold artifacts, but not the current Flag.
5. Record an independent PASS/FAIL for every stage; fail on a missing/mismatched Flag, incorrect identity, refused service, broken actual interface, or timeout.
6. Verify that a reused Flag is the same correct `quiz.answer` in every relevant Challenge. A Lab may have any number of stage Flags and reusable Challenges; do not assume every Lab has exactly two.
7. Keep the test client ephemeral and isolated; never publish it as an AttackBox or target image. Clean up target, client and test network.

Test constraints:

- The client cannot mount the target filesystem, access its Docker socket, or use `docker exec` to obtain a Flag.
- It must use the actual network/terminal/user workflow to **read** the stage's Flag; source inspection, a DB seed query from outside the vulnerability, or checking file permissions alone is insufficient.
- No mock vulnerable program, fake interface, test-only backdoor, runtime Flag injection or public Internet exposure.
- Basic build, health and generic application smoke checks are useful but **not evidence that any Flag is reachable**.

**Status labels must be precise.** Stage-based Flag accessibility checks establish that each active objective works from its named prerequisite. They do not, by themselves, demonstrate the *entire* reconnaissance → exploitation → privilege-escalation chain end to end. Report stage coverage separately and reserve any "complete full-chain E2E" label for actual full-chain evidence. A failed individual stage blocks declaring that Flag deliverable.

### F. Engineering smoke and curriculum consistency

Keep the existing build/start/health/smoke checks. Add the Lab's paths to the relevant workflow path filters so unrelated Labs are not rebuilt unnecessarily.

Update `web-curriculum.yml` to check the selected Lab's Flag generator determinism and target/Challenge consistency. Avoid duplicating unrelated test logic or changing unrelated Labs.

### G. Evidence and status

Record engineering build/health and application fidelity separately from optional E2E. Only after each active Flag has been read through its real stage and the relevant independent CI has passed:

- Record the stage-by-stage Flag result and prerequisites. Set `e2e_ci_status` to `passed` only if its declared evidence semantics are met; otherwise retain `configured` and report passed stage reachability independently. Deferred stages remain explicitly unverified.
- Record the exact workflow path, successful run URL and tested commit SHA in `catalog/web-curriculum.json`.
- Update `lab_ci_status` and validated skills only when supported by that run.
- Regenerate inventory counts and coverage using `scripts/generate_lab_skill_coverage.py` rather than hand-editing the generated blocks.
- Update the design plan if its summary or current position changed.
- Never mark `passed` based only on code review, syntax checks, smoke tests or a historical run from another commit.

Use these E2E states consistently:

- `pending`: no dedicated Lab E2E workflow yet.
- `configured`: workflow exists but the latest relevant run has not passed.
- `passed`: the actual isolated attacker completed the intended path and retrieved the exact Flag.
- `failed`: the latest relevant E2E run failed; preserve the failure reason and distinguish it from normal CI results.

### H. Mandatory documentation sync at Lab completion

**A Lab is not finished just because its code, image or PR is ready.** Update the relevant files in the same Lab PR before marking the active scope complete:

1. `labs/<slug>/README.md`: real component versions and services, Docker runtime constraints, which Challenges/Flags are delivered, which stages are deferred, and what CI actually verified.
2. `labs/<slug>/writeup.md`: preserve the source-backed discovery/exploitation research, describe the implemented learner path and any reconstruction differences; do not erase original research or pretend deferred steps work.
3. `challenges/**/<slug>/*.md`: category, objective, hints, `lab` binding, and versioned `quiz.answer` for **every active Challenge**; remove/defer only the unpublished Challenges.
4. `catalog/web-curriculum.json`: current machine and Challenge scope, implemented versus validated skills, completion/E2E state, actual tested commit, workflow URL and any remaining limitations; do not promote smoke to E2E.
5. Run `python3 scripts/generate_lab_skill_coverage.py` and commit any generated changes to `docs/LAB_SKILL_COVERAGE.md` and `docs/EXISTING_WEB_LAB_INVENTORY.md`. Never hand-edit their generated regions.
6. Update the affected candidate/selection/roadmap research when a machine's selection or construction status changes; **retain the historical findings, source links and original analysis**. Correct current-state references without deleting useful research.

Before merge, review the PR diff against this checklist. After merge, check main build/publish evidence; if new verified evidence changes a claim, sync the relevant catalog/README/generated reports in a follow-up documentation commit. Never silently leave a finished Lab marked as merely planned, or record an unverified phase as passed. Worker deployment is outside this checklist.

## 4. GitHub collaboration and merge procedure

- Create one focused branch from the current `main` for the selected Lab.
- Keep the PR limited to that Lab, its Challenge/Writeup, its dedicated workflows, and the necessary catalog/inventory documentation.
- Run the actual PR checks. Read job steps and logs for failures; do not infer success from workflow creation or queued status.
- Fix failures in the same Lab branch. Re-run the checks after the final code change.
- Merge after relevant PR checks pass; a narrowed active Challenge scope must be recorded, with deferred stages explicitly not published.
- After merge, verify that `main` builds/publishes changed images; do not rerun full exploitation E2E merely because the PR merged.
- Preserve evidence for the tested commit and actual active Challenge objectives.
- Leave unrelated branches and PRs alone unless explicitly asked to clean them up.

## 5. Known lessons from completed Labs

- **Bike:** Handlebars 4.1.2 was not the vulnerable version for the reproduced chain; the Lab was corrected to affected 4.1.1. Verify dependency advisories and upstream versions before pinning a vulnerable package.
- **Precious:** a normal PDF conversion smoke test did not prove command injection. The independent HTTP attacker had to execute the actual PDFKit 0.8.6 path and read the exact Flag.
- **GoodGames:** the first E2E attempt exposed two real integration defects: the read-only target's `/data` tmpfs was not writable by UID/GID 1000, and the Flag response included a trailing newline not handled by the attacker's initial matcher. Fix the runtime mount ownership and parse the actual rendered output; do not weaken the Flag comparison.
- A failed CI run is useful evidence. Read its logs, identify the exact failed stage, fix the real cause and rerun. Do not conceal or relabel failures as passes.

## 6. Handoff checklist for a new conversation

When continuing this project in a new conversation:

1. Read this playbook.
2. Read the current `main` version of `catalog/web-curriculum.json` and `docs/EXISTING_WEB_LAB_INVENTORY.md`.
3. Confirm the current main commit and the next Lab in the inventory.
4. Inspect that Lab's actual files and original source/writeup before making changes.
5. Work on that one Lab only.
6. Do not ask the user to repeat the requirements in this document.
7. At the end, report only the meaningful result: what changed, E2E evidence, merge/main status, and the next Lab.

**Handoff rule:** always read the live catalog and inventory at the start of a session. They are the only source for completed/pending status and next-Lab selection.
