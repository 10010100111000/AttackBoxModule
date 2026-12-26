# Agent Instructions — TryToPwn Lab 开发与验收

本仓库用于**复刻教学型 Web / 系统应用（Lab）**：以参考软件和运行环境为基准，构建真实可运行的应用、服务与初始数据，并在此基础上保留具有教学意义的特定缺陷行为或配置状态，配套质量验证与中文课程题面。

## 任务路由（按需阅读，避免全量加载）

| 你的任务 | 读取文档 | 范围边界 |
|---|---|---|
| 复刻 / 开发新 Lab | [LAB_PRODUCTION_PLAYBOOK.md](docs/LAB_PRODUCTION_PLAYBOOK.md) | 独立分支与 PR；完成实现、Seed、验收测试与题面 |
| 仅对指定 Lab 做验收或修缺陷 | [LAB_PRODUCTION_PLAYBOOK.md](docs/LAB_PRODUCTION_PLAYBOOK.md) 第 4 节 | 只处理用户指定项，不顺带重构其他页面或 Lab |
| 仅修改某份 Challenge 文案 | [CHALLENGE_AUTHORING.md](docs/CHALLENGE_AUTHORING.md) + [CHALLENGE_AUTHORING_STANDARD.md](docs/CHALLENGE_AUTHORING_STANDARD.md) | 只改指定文案，不审查整台 Lab |
| 修改 Tag 或分类 | [CHALLENGE_TAXONOMY.md](docs/CHALLENGE_TAXONOMY.md) | 使用规范词表，不自造同义词 |
| 编辑 `book/` 教材 | [book/AGENTS.md](book/AGENTS.md) | 与 Lab 分支隔离 |

既有已交付 Lab 默认不做批量审查或整改；不默认生成 `research.md`、`implementation.md`、`validation.md`、`review.md` 等过程报告；Writeup 仅在用户明确要求时编写。

冲突优先级：用户本轮明确要求 > 平台实际解析器与发布行为 > 本文件 > Playbook > 各专项规范 > 历史计划/报告。

## 核心开发与验收准则

1. **以参考软件为基线**：先研究参考目标实际提供的服务、组件、页面、路由、正常业务、用户角色、数据结构和运行关系，再确定实现范围。保留已确认的重要功能与普通路径；不围绕单一教学目标拼装空壳，也不硬凑参考目标不存在的模块。
2. **尊重原有技术设计，前端开源优先**：优先复用原始项目及对应版本，保持关键组件、服务关系、运行方式、数据流和权限模型。Web 前端严格遵循 [LAB_PRODUCTION_PLAYBOOK.md](docs/LAB_PRODUCTION_PLAYBOOK.md) 的 Source First 顺序：原版开源源码 → 同类开源应用 → 开源模板/组件 → 局部补写；完成开源检索与评估后仍无合适基础，才允许从零编写主要前端。确需替换或重写时，说明原因并验证行为等价；不得为了开发方便静默删减核心功能或用静态页面、模拟接口替代真实业务。
3. **研究结论有来源**：优先查阅原始源码、官方文档和固定版本资料，并尽可能使用多个独立公开来源交叉核对页面、组件、数据和实际行为。Writeup 用于补充和交叉验证事实，不照搬其叙述；来源冲突或资料不足时标明待确认，不凭猜测补造功能。
4. **缺陷行为真实可复现**：在完整可运行的应用基础上，使用参考环境对应的版本、配置和实现机制复现指定行为；自设训练场景如实标注，不冒称 CVE。不添加专供测试读取结果的捷径接口或硬编码输出。
5. **验证目标嵌入真实业务**：将检查点 Flag 嵌入合理业务对象（数据库记录、受保护 API、授权后页面状态、会话/缓存或必要文件），由版本化 Manifest 固定并同步至 `quiz.answer`。
6. **完整性与运行验收分开**：分别核对参考功能是否落实、正常业务是否可用、特定缺陷行为是否符合预期，以及端到端流程是否通过。Flag 可取得或 E2E 通过，不单独代表参考软件已完整还原。测试脚本不得先自造本应由正式 Seed 提供的初始数据；只报告实际执行且对应当前提交/镜像的结果。

   **E2E 前强制复刻复盘（硬门禁）**：任何正式 E2E 命令、工作流或 CI 验收启动前，必须先完成 [LAB_PRODUCTION_PLAYBOOK.md](docs/LAB_PRODUCTION_PLAYBOOK.md) 的 G3.5 复刻真实性复盘并得到明确 PASS。复盘必须重新对照原靶机证据与当前实现，逐项核对原版服务/版本/入口/页面与路由/正常业务/客户端交互/用户角色/数据与权限/漏洞机制/完整攻击链/Flag 及兔子洞；每项给出“原版证据 → 仓库实现位置 → 实际验证方式”。核心项缺失、被静态占位或模拟行为替代、关键事实未确认、或存在无法解释的偏离时，立即阻断 E2E，先回到研究/实现阶段修复。不得先跑 E2E 看能否通过，也不得把 E2E PASS 或 Flag 可取得当作复刻真实性的证明。复盘后若改动运行实现、Seed、配置、漏洞路径或 Flag，必须重新过门禁。

   **渐进目标的 E2E 不重复跑前缀**：玩家侧每道 Challenge 必须能从全新初始状态独立开始；这不等于 CI 必须为每道渐进 Challenge 分别创建靶机并重复相同攻击链。若 Web → User → Root 属于同一条连续路径，一次从全新靶机、非特权外部客户端出发并到达最高目标的完整 E2E，应在真实路径中逐一验证沿途每个 Flag；该次运行可同时作为共享前序路径的较低阶段 Challenge 的 E2E 证据。只有入口、Seed/配置、攻击路径或权限上下文实质不同，且最高目标链未覆盖该目标时，才增加独立 E2E。不得跳过中间步骤，也不得用容器内直读 Flag 代替玩家路径。
7. **题面独立、风格自由且事实准确**：每道 Challenge 不依赖其他题目的完成记录或运行时状态；Web 阶段直接提供应用入口，更深阶段从基础环境检查开始覆盖必要前序步骤。玩家可见的 Summary、正文、Quiz 和 Hint 使用自然简体中文；文件名/显示名称可以使用有辨识度的英文或中文，不强制中文化，也不批量改名。正文风格按原题气质和业务选择，可以是 HTB 式简洁介绍、风趣/鼓励/挑战/轻微嘲讽、角色扮演、人物对话、任务委托、故障通报或其他自然表达；不强制统一模板，不要求每题都写成严肃的安全审计委托。风格可以虚构，技术事实必须与实际靶机一致。不重复平台已展示的 IP、默认端口或启动说明。
8. **Category 与 Tag 分层**：`category` 是一个较大的学习方向（如 `Web Security`、`Linux Fundamentals`、`Linux Privilege Escalation`）；`tags` 是更细的实际漏洞、权限机制、协议或技能点。Web 题使用 `Web Security` 作为 Category，不能用一个泛化的 `Web` Tag 代替；应按真实考点选择 `SQLi`、`Path Traversal`、`SSTI`、`SSRF`、`File Upload` 等细分 Tag。其他类别同样按实际考点细分，遵循 `docs/CHALLENGE_TAXONOMY.md`。


**域名与 Host/hosts 映射（强制硬门禁）**

- **默认直接 IP 访问**：玩家可以通过平台分配的 IP（必要时加端口）访问并完成既定路径时，不得要求手工配置 hosts/DNS，也不得为了好看凭空增加 VHost。单站点应接受 IP 访问；容器内部的 DNS/hosts 不代表玩家必须映射。
- **只有真实依赖才映射**：仅当 Host/VHost 区分、DNS/AXFR 发现、绝对 URL/回调、同源/Cookie 或 Host 校验确实依赖名称时保留；依据运行配置和实际路径逐项核对。隐藏 VHost 名不能提前写进初始题面。
- **统一短域名**：本项目新建和维护的玩家侧训练域名使用私有顶级域 `.ttp`，不包含 `trytopwn`，完整 FQDN 最多 **3 层（3 个标签，含 ttp）**；标签的字符长度不强制等于 3，但优先短、易输入的名称。优先 `lab.ttp`、`dev.lab.ttp`、`crm.lab.ttp` 结构；禁止四层及以上的名称，不使用 `*.htb` 承载项目服务。
- **迁移必须成套变更**：更改 Host 时同时核对 DNS zone/记录、Web/反代 Host、应用绝对地址/重定向/Cookie、Seed、容器健康检查、测试夹具和 CI、所有受影响 Challenge 正文、已存在的 Writeup；不得只改文档。发现链保持一致，初始入口不得提前泄露隐藏域名。历史来源/外部资料中仅作为原版引用的域名不视为玩家入口。
- **验收与阻断**：新增或变更的玩家域名必须提供必要性说明及与具体配置对应的测试；无依据的 hosts 依赖、不规范的层级、运行配置/题面/Writeup/CI 不一致，均阻断交付。迁移后先做静态契约和正常业务检查，再按受影响路径验证 Host/DNS/玩家 E2E；未执行的运行验收不得宣称 PASS。

## 镜像、清单与发布门禁（强制）

- **PR 阶段**：先完成 G3.5 复刻真实性复盘并 PASS，再对受影响 Lab 构建测试镜像，完成启动/Healthcheck、Seed 与正常业务检查、Flag/Manifest/Quiz 一致性检查，以及覆盖每个独立 Flag 目标的端到端验收测试。未通过 G3.5 不得启动 E2E；全部通过后方可合并。
- **main 阶段**：仅对构建输入（Dockerfile、镜像内源码、依赖、初始化脚本等）变化的 Lab 自动构建正式镜像、检查 Healthcheck、推送 GHCR 并登记版本与 Digest。不重复运行 E2E 与一致性检查；仅改文案、测试、文档或 Catalog 不重建镜像。
- **版本与清单**：新 Lab 首次正式版本为 `v1.0.0`，已有 Lab 自动递增；正式标签不可变，不依赖 `latest`，保留旧版本供回滚。PR 与 `main` 允许 Digest 不同，但须来自同一已合并源码和一致构建配置。Flag 版本与镜像版本独立管理。
- **唯一数据源**：
  - `catalog/lab-images.json`：与所有 `labs/<slug>/Dockerfile` 一一对应，唯一维护镜像版本、Digest、Git SHA 与发布证据。
  - `catalog/web-curriculum.json`：只维护 Web 课程、技能映射与 E2E 证据。
  - `catalog/web-competencies.json`：维护技能定义。
- **无永久排除**：所有 Lab 遵守同一发布门禁；真实阻断只影响对应 Lab 并记录原因与解除条件。人工仅可重跑失败工作流，不绕过门禁或覆盖已发布版本。

## 常用校验命令

```bash
python3 scripts/validate_lab_image_catalog.py   # 校验 Dockerfile 与 catalog/lab-images.json 一一对应
python3 scripts/validate_web_curriculum.py      # 校验 Web 课程目录与技能映射
python3 scripts/generate_lab_skill_coverage.py  # 同步生成技能覆盖率与清单摘要（勿手改统计区）
```

## 完成标准

在最终 PR 提交上完成：G0 参考基线及实现映射可核对、G3.5 复刻真实性复盘 PASS、重要原版功能没有无说明遗漏、正常业务可用、全新空库 Seed 正确、权限边界清晰、容器启动/重启正常、Flag/Manifest/Quiz 一致、外部路径 E2E 通过、Challenge 审校完成、相关 Catalog 与校验脚本通过。任何未验证项或与参考目标的已知差异必须在汇报中明确列出。
