# Lab Production Playbook

**Purpose:** durable handoff for continuing the existing trytopwn Labs one at a time. Read this file before acting on any request such as “下一台靶机” or “继续”.

## 1. Source of truth and current position

- Repository: `10010100111000/AttackBoxModule`
- Work only from the current `main` inventory. Do not start a new Lab while existing main-branch Labs remain in the agreed queue.
- `catalog/web-curriculum.json` is the structured source of truth for Lab state, E2E status, workflow path, evidence URL and commit SHA.
- `docs/EXISTING_WEB_LAB_INVENTORY.md` is the human-readable inventory and next-Lab queue.
- `docs/WEB_LAB_DESIGN.md` is the broader Web curriculum and design plan.
- `docs/CHALLENGE_TAXONOMY.md` defines the extensible Challenge categories and Tag rules.
- `docs/CHALLENGE_AUTHORING_STANDARD.md` documents the actual AttackBox Challenge importer contract, story-writing conventions and sibling official writeup layout.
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
10. Keep a clear Lab `README.md` and optional full-machine internal `labs/<slug>/writeup.md`. Each active Challenge must use `challenges/<challenge-slug>/<title>.md` and its own sibling `writeup.md` for platform-visible official solutions. Use the actual parser's flat slug structure; no category subfolder.
11. Do not ask the user to manually verify the Lab. PR checks should verify the active learning objectives without pretending deferred or untested stages have passed.
12. Keep this workflow limited to repository-side Lab implementation, documentation and CI. Platform deployment and runtime operations are outside this task.

### Web application fidelity (mandatory for new builds and existing Lab reviews)

A Lab must reproduce a functioning application and its ordinary business surface, not merely the pages needed for an intended vulnerability.

- Identify the original application, frontend framework or template/theme, backend framework or CMS, runtime, database/storage, plugins, and relevant versions. Distinguish confirmed evidence from inference or unknowns; never invent a framework to fill a gap.
- Prefer the complete licensed upstream application and original frontend assets when available. Pin the release or commit, preserve license notices, and keep original templates, routing, controllers, persistence, and non-target features rather than replacing them with a hand-written lookalike.
- If only a UI template is available, reuse that template and implement the ordinary business operations using a source-supported stack. If the original is private, reconstruct observable behavior from screenshots, documentation and independent references; explicitly label approximations. Do not copy unlicensed private source.
- Preserve the original navigation, public and authenticated areas, real forms and state changes, ordinary data and error responses, search/filtering, account flows, and other observed functions where relevant. Seed data should resemble the original context. Do not invent extra functionality or content when the original is genuinely sparse.
- Do not replace ordinary routes with static screenshots, placeholder buttons, fake APIs, hard-coded success responses, or attack-only endpoints. Reuse the real application's default functions where possible. Make only necessary integration changes for the isolated container.
- Each Lab README must include a **Web application fidelity** section: source and version, frontend/backend stack, storage, reused and authored components, normal feature inventory, known deviations, and actual validation evidence. A source-level feature is not automatically a runtime-tested feature.
- Routine CI verifies the image build, startup, health, normal pages and representative business flows, and versioned Flag/Challenge consistency. Offensive E2E is not a mandatory PR or release gate; retain historical evidence and distinguish it from current engineering smoke results. Never record untested functions as verified.

For existing Labs, review one Lab at a time in first-submission order; compare with original evidence, fix confirmed gaps in a focused branch, rerun relevant CI and complete the review before moving on. If a genuine upstream project is already complete, prefer targeted fixes and verification over gratuitous rewriting.

### Challenge and Lab reuse

A **Challenge is a learning/assessment unit; a Lab is the reusable runtime environment**. They are not one-to-one.

- One Lab image/container may serve multiple Challenge Markdown files. Each Challenge links to the Lab through its `lab: <slug>` front matter.
- Each Challenge should test a defined subset of skills and have its own objective and Flag answer(s). Different Challenges may use different Flags, or intentionally reuse a Flag when the learning design is cumulative.
- A Challenge may combine several skills when the intended exercise is an integrated path. A separate focused Challenge may reuse the same Lab to isolate one part of that path.
- Do not create another Docker image, copy of the vulnerable application, or near-duplicate Lab merely because a new Challenge targets a different skill.
- Keep technical details and test evidence at Lab level. Each Challenge contains independent, varied in-world narrative and an explicit Flag destination in quiz.title/prompt, **without hint fields or attack-path spoilers**; put its official solution in its own sibling `writeup.md`. A Lab-level writeup may cover the complete chain, but is not imported by the platform.

CI should build the Lab image once and verify normal services and Flag consistency against that same image where practical. If an independent E2E is explicitly run, use **one fresh instance** and check the exact Flag(s) for the selected objective(s). Do not launch a second full instance merely to prove Flag randomness or isolation; only add multi-instance tests when the specific vulnerability or isolation requirement genuinely needs them.

### Challenge 编写规范与提示词

本节是 **AttackBoxModule 新 Lab、现有 Challenge 审核与后续交接的玩家视角内容标准**。Markdown 的字段、目录、导入规则和阶段身份以 [AttackBox 平台内容编写指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 和实际解析器为准；主分类与 Tag 术语以 [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) 为准。不得为了统一文案修改已验证的真实漏洞或 Flag 机制。

**先理解独立 Challenge，再关联系统**：

1. 审核历史内容时，按每份 **Challenge 首次提交的 Git 时间**逐份处理；不要仅按 Lab 遍历后把一台机器的综合题和专项题视为同一份内容。先读该 Challenge 的题面、Quiz、现有题解，再通过 `lab: <slug>` 检查 Lab 代码、正常业务功能、真实入口、Flag 位置和实际证据。
2. 制作新 Lab 时，先核实应用及其真实可用目标，列出拟承载的 **每份 Challenge → 独立学习目标 → Flag/Quiz 阶段 → 关联 Lab**。一个 Lab 可有多份不同 Challenge，同一阶段可有意复用 Flag；不能无依据增加 Flag、伪造业务或强行加入 Root 阶段。
3. **按 Challenge 的目标决定题面，不按整个 Lab 的漏洞清单通写**。综合 Challenge 可以包含多阶段，专项 Challenge 不需要把别的阶段透露给玩家。

**各字段职责，禁止无意义重复**：

| 项目 | 必须传达什么 | 不应该出现什么 |
|---|---|---|
| `summary` | 独有、稍有悬念的业务故事与吸引力；与真实网站/服务相符 | 每台都写“检查网站寻找漏洞获取 Flag”；假造不存在的业务；直述全部攻击链 |
| 正文 | 平台的真实业务与玩家角色；公开入口、访问方式；一小句考察方向 | 默认套用 `## 场景` / `## 任务`；复述每道 Quiz；泄露隐藏入口、账号、参数、payload、Flag 精确存储位置 |
| `quiz.title` | **明确 Flag 的目标角色或业务区域**：例如服务账户、后台、内部数据、系统管理员；不公开隐藏绝对路径或漏洞位置。 | “Web Flag”“获取 Flag”等含糊标题；透露具体利用技术、请求参数或 payload |
| `quiz.prompt` | 只描述需要提交的 Flag 和必要的授权范围、目标业务角色；不同题目可用不同语言表达，不暴露隐藏路径。 | 利用步骤、检索指令、漏洞暗示、技术答案，或与目标不相关的多余教学文字 |
| `quiz.hint` | **本题库不填写该字段**；题目不靠提示字段引导。 | 漏洞入口、请求参数、payload、现成利用命令及暗示性的解题建议 |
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
你正在维护 trytopwn 的 AttackBoxModule 题库。先阅读 main 分支的 docs/LAB_PRODUCTION_PLAYBOOK.md
（本节）、docs/CHALLENGE_TAXONOMY.md，以及 AttackBox/docs/content-authoring.md 的实际字段规范。

本轮只处理一份 Challenge；从该 Challenge 出发，经 lab: <slug> 关联真实 Lab。
新建 Lab 时先核对原始来源、实际组件、正常业务流程和 Flag/权限边界，再划分各独立 Challenge。
历史 Challenge 整理按各文件首次提交时间逐份审核，不按 Lab 一次批量改写。

按这个顺序执行并提交：
1. 核查 Challenge 正文、Quiz 的 title/prompt（移除 hint）、summary、category、tags、lab，
   对照真实业务入口、目标阶段、Flag 位置和既有 writeup；区分已验证事实与推断。
2. 为玩家写有悬念但真实的 summary；正文说明网站/服务的真实背景、公开访问入口，
   以及一小句考察方向；不强制“场景/任务”标题，不提前告知隐藏入口或漏洞位置。
3. quiz.title 明确目标 Flag 所属的业务角色或区域，不给隐藏绝对路径或利用方法；quiz.prompt 简洁描述提交目标。
   不填写 hint 字段，也不在题面以技术线索引导漏洞路径。
4. 从真实考察知识点生成合适数量的 tags（最多 8 个，每个 1–32 字符），
   优先标准术语，并区分同 Lab 下不同 Challenge 的范围。
5. 检查同目录 writeup.md，缺失时依据真实代码、来源和验证证据补齐；
   明确写出发现、利用、Flag 可达性、根因和修复，不能编造未验证的步骤。
6. 验证解析语法、Flag 答案、CI Manifest、阶段顺序及 lab 绑定一致；
   既有阶段 title 的修改须先核对用户进度影响。只提交本份 Challenge 所需文件。
7. 最后报告改动前后对比、关联的 Lab、真实性依据、实际检查结果和未验证部分。
不要用笼统句子敷衍，不要把 Writeup 泄露到玩家题面，也不要修改无关靶机。
```

**完成前逐项自检**：公开入口真的可达吗？Quiz 是否只给目标而没有答案？`prompt` 是否清楚、简短、不泄露攻击路径？Tag 是否覆盖真实学习目标且没有凑数？同 Lab 的别的 Challenge 有没有被误当成这题的目标？`writeup.md` 是否存在且没有编造？答案、阶段身份、CI 与文档是否一致？未验证的内容是否明确保留为未验证？

## 3. Required implementation workflow

### A. Inspect before editing

For the selected Lab, inspect:

- All current files and directory layout on `main`.
- Existing Dockerfile, base image, runtime user, exposed ports, healthcheck and resource use.
- Actual vulnerable application routes, database schema, dependencies and exact versions.
- Existing Challenge front matter, Flag count and answer format.
- Existing smoke/build workflows and catalog entry.
- Supplied PDFs, writeups and authoritative upstream source where relevant.

Do not assume the inventory summary is fully current. Read the actual source files and compare them with the original writeup/source. Keep the task limited to the selected Lab.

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
- Store the Flag at the natural target of the vulnerability: an existing database/business record, protected page/API response, application data, uploaded object or filesystem path as appropriate. Do not force every Flag into a local file. CI must bake the generated release value into the image at that location.
- Add a standalone `exploit.py` or equivalent independent player only when useful for the real intended route.
- Maintain a Lab-level technical writeup if useful for the entire machine. For every active Challenge, prepare a sibling `challenges/<challenge-slug>/writeup.md` that covers that Challenge's scope, underlying behavior, Flag retrieval, root cause, and validation limits. The platform does not import a writeup stored only in `labs/<slug>/`.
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
3. `challenges/<challenge-slug>/<title>.md` plus same-directory `writeup.md`: use YAML `category`, `level`, `lab` and creative `summary`, clearly name the Flag's target file/record in every `quiz.title` and `prompt`, sync versioned `quiz.answer`, and do not include hint fields or attack-path spoilers. The parser ignores category/slug/title nesting; remove/defer only unpublished Challenges.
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
