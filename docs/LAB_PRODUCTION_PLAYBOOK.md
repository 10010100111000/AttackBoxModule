# Lab Production Playbook

**Purpose:** durable handoff for continuing the existing trytopwn Labs one at a time. Read this file before acting on any request such as “下一台靶机” or “继续”.

## 1. Source of truth and current position

- Repository: `10010100111000/AttackBoxModule`
- Work only from the current `main` inventory. Do not start a new Lab while existing main-branch Labs remain in the agreed queue.
- `catalog/web-curriculum.json` is the structured source of truth for Lab state, E2E status, workflow path, evidence URL and commit SHA.
- `docs/EXISTING_WEB_LAB_INVENTORY.md` is the human-readable inventory and next-Lab queue.
- `docs/WEB_LAB_DESIGN.md` is the broader Web curriculum and design plan.
- `docs/CHALLENGE_TAXONOMY.md` defines the extensible Challenge categories and Tag rules.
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

A Lab must reproduce a functioning application and its ordinary business surface, not merely the pages needed for an intended vulnerability.

- Identify the original application, frontend framework or template/theme, backend framework or CMS, runtime, database/storage, plugins, and relevant versions. Distinguish confirmed evidence from inference or unknowns; never invent a framework to fill a gap.
- Prefer the complete licensed upstream application and original frontend assets when available. Pin the release or commit, preserve license notices, and keep original templates, routing, controllers, persistence, and non-target features rather than replacing them with a hand-written lookalike.
- If only a UI template is available, reuse that template and implement the ordinary business operations using a source-supported stack. If the original is private, reconstruct observable behavior from screenshots, documentation and independent references; explicitly label approximations. Do not copy unlicensed private source.
- Preserve the original navigation, public and authenticated areas, real forms and state changes, ordinary data and error responses, search/filtering, account flows, and other observed functions where relevant. Seed data should resemble the original context. Do not invent extra functionality or content when the original is genuinely sparse.
- Do not replace ordinary routes with static screenshots, placeholder buttons, fake APIs, hard-coded success responses, or attack-only endpoints. Reuse the real application's default functions where possible. Make only necessary integration changes for the isolated container.
- Each Lab README must include a **Web application fidelity** section: source and version, frontend/backend stack, storage, reused and authored components, normal feature inventory, known deviations, and actual validation evidence. A source-level feature is not automatically a runtime-tested feature.
- Routine CI verifies the image build, startup, health, normal pages and representative business flows, and versioned Flag/Challenge consistency. Offensive E2E is not a mandatory PR or release gate; retain historical evidence and distinguish it from current engineering smoke results. Never record untested functions as verified.

For existing Labs, review one Lab at a time in first-submission order; compare with original evidence, fix confirmed gaps in a focused branch, rerun relevant CI and complete the review before moving on. If a genuine upstream project is already complete, prefer targeted fixes and verification over gratuitous rewriting.

### Challenge 文案与题解规范（玩家视角）

**审查顺序以 Challenge 为单位，而不是以 Lab 为单位**。先根据 Git 历史确认每份 Challenge 的首次提交时间，逐个检查原文、测验标题、题干、提示、简介、Tag、访问说明和对应题解；随后通过 `lab: <slug>` 追溯真实的业务入口、目标 Flag 和运行方式。一个 Lab 对应的每份独立 Challenge 都要单独审核，不能因为综合题已检查而跳过其他题。

- **测验标题给出恰到好处的目标，不暴露藏匿细节**：例如“获取管理员面板中的 Flag”“获取内部数据库中的 Flag”“获得普通用户的 Flag”。避免只有“Web Flag”“获取 Flag”，也不能把数据库名、表名、文件路径、用户名、参数、漏洞点、payload 或完整攻击链写入标题。
- **测验题干只明确要去哪里、获得什么**：以玩家能理解的业务区域、身份或权限层级标识目标；必要时说清提交完整 Flag。除非不说明就无法作答，不把内部主机名、具体 Flag 文件位置、路径或漏洞方法泄露给玩家。
- **正常访问方式与隐藏发现必须分开**：Web-only Challenge 必须告诉玩家真正可用的公开站点 URL、端口与必要的首个 hosts 映射；但不能为了方便配置而提前列出需要通过枚举发现的隐藏域名/后台入口。后续发现的虚拟主机由玩家自行添加 hosts。非 Web-only 题说明连接目标 IP 的方式，不必替代端口扫描。
- **简介要有风格而不重复**：`summary` 可以有悬念与适度的夸张，但必须与真实 Web/服务业务相符。不要使用大量同模板“从公开页面调查，找到漏洞并提交 Flag”的句子。
- **Tag 可用于知识检索，但不应公开剧透整条利用链**：通常 0–3 个；过于精确的标签会直接暴露入口或后续步骤时，优先采用较宽的服务/技术方向标签，或省略，不机械复刻漏洞步骤。
- **不强制背景、场景、任务三件套**：正文保留必要业务介绍和入口说明即可。平台已经分开展示描述与测验阶段，避免重复任务。
- **每个已开放的 Challenge 目录应提供 `writeup.md`**：技术路径和 Flag 的精确位置属于 Writeup。题解须以实际实现和可信证据为依据，包含侦察、正常功能、漏洞发现、利用、Flag 获得、根因与修复；同一 Lab 的综合题及聚焦题需要分别描述各自的考核范围。
- **不得破坏现有状态**：内容修改保留 `quiz.answer`、`kind: flag`、`match`、阶段顺序和 `lab` 绑定；Flag 值的同步由原有版本化发布流程负责，不擅自调整靶机行为。

### Challenge and Lab reuse

A **Challenge is a learning/assessment unit; a Lab is the reusable runtime environment**. They are not one-to-one.

- One Lab image/container may serve multiple Challenge Markdown files. Each Challenge links to the Lab through its `lab: <slug>` front matter.
- Each Challenge should test a defined subset of skills and have its own objective and Flag answer(s). Different Challenges may use different Flags, or intentionally reuse a Flag when the learning design is cumulative.
- A Challenge may combine several skills when the intended exercise is an integrated path. A separate focused Challenge may reuse the same Lab to isolate one part of that path.
- Do not create another Docker image, copy of the vulnerable application, or near-duplicate Lab merely because a new Challenge targets a different skill.
- Keep the Lab README and technical implementation evidence at the Lab level; keep learner-facing objectives and hints in each Challenge file. A Lab-level writeup may cover the full chain and link the relevant focused Challenges.

CI should build the Lab image once and verify normal services and Flag consistency against that same image where practical. If an independent E2E is explicitly run, use **one fresh instance** and check the exact Flag(s) for the selected objective(s). Do not launch a second full instance merely to prove Flag randomness or isolation; only add multi-instance tests when the specific vulnerability or isolation requirement genuinely needs them.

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
