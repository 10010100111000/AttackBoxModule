# Cursed Stale Policy — 内部验收记录

> 本文件是内部研发与验收资料，不属于 AttackBox 玩家内容。

## 审查范围

- Challenge 元数据、Tag、正文与 Quiz：`challenges/cursed-stale-policy/cursed-stale-policy.md`
- 玩家 Writeup：`challenges/cursed-stale-policy/writeup.md`
- Lab 运行说明：`labs/cursed-stale-policy/README.md`
- CSP 中间件、Redis 缓存、WebSocket、审阅路由、队列 Worker、管理员浏览器和回调处理。
- 正常业务测试、独立玩家攻击测试、Flag Manifest 与专属 GitHub Actions 工作流。

## 真实实现核对

### CSP nonce

`challenge/backend/utils/redis.js` 中的 `getCachedCSP()`：

1. 首先读取 Redis 的 `cachedCSPHeader`。
2. 如果该值存在，直接返回缓存的完整 CSP 策略。
3. 只有缓存不存在时才通过 `crypto.randomBytes(16)` 生成 nonce，并将策略写入 Redis。
4. 缓存没有 TTL，也没有按 HTTP 响应重新生成 nonce。

`middleware/cspMiddleware.js` 将该策略加入普通页面响应。因此首页和 Guidelines 页面会使用相同 nonce。该行为是本题的核心漏洞。

### 审阅流程

- 首页前端建立 WebSocket 连接后自动请求默认 CSP，并将其显示在 CSP 编辑器中。
- 访客提交的审阅内容通过 WebSocket 进入 `triggerXSS()`。
- 内容写入 Redis，并通过 Bull 队列派发任务。
- Worker 打开 `/xss?job_id=...`，路由从 Redis 取回内容，模板以未转义 HTML 输出。
- 管理员浏览器在访问审阅页前设置 Flag Cookie。
- 带有复用 nonce 的内联脚本在审阅页面的 CSP 下执行。
- 原题预期脚本读取 `document.cookie`，通过同源 POST 将 Cookie 放入 JSON Body。
- `handleCallback()` 将请求头、查询参数和 `req.body` 写入 Redis；公开的 `fetch_logs` 操作返回请求历史，前端可以查看 Raw Data 中的 JSON Body。

### HttpOnly 说明

Bot 将 Flag Cookie 设置为 `httpOnly: false`。原题公开解法通过 `document.cookie` 读取它，再 POST JSON 到 `/callback`。HttpOnly 缺失不是 CSP nonce 重用本身的成因，但它是原题预期 Cookie 读取路径的条件。

需要注意，当前 Callback 还会记录请求头；因此即使测试使用另一种依赖自动附带 Cookie 的请求，也可能通过 Header 日志读到 Cookie。这是一个替代取值路径，不应取代原题预期的 `document.cookie` → JSON Body → Raw Data 路径。

## 真实 CI 证据

历史 GitHub Actions 运行：

- Workflow：Cursed Stale Policy versioned Flag and real-browser E2E
- Run：[#48384018487](https://github.com/10010100111000/AttackBoxModule/actions/runs/48384018487)
- Job：`csp-real-browser-e2e`
- Job ID：`148589440141`
- 结果：**success**
- 时间：2026-12-09

该次历史运行成功验证了之前的替代取值路径：

1. 版本化 Flag 生成与同版本幂等性检查。
2. Manifest、镜像内 Flag 和 Challenge Flag 答案一致性检查。
3. 目标镜像和隔离攻击端镜像构建。
4. 首页/Guidelines 正常业务和静态资源 smoke。
5. 首页与 Guidelines nonce 重用检查。
6. 通过公开 WebSocket 提交带 nonce 的审阅内容。
7. 等待真实 Chromium 审阅任务执行。
8. 通过同源 GET 请求触发 Callback，浏览器自动附带 Cookie，再从请求 Header 日志中取值。

这份历史记录证明 nonce 重用、审阅脚本执行和请求日志暴露都能在真实浏览器中发生；**但它没有验证本次恢复的原题预期路径**（`document.cookie` → POST JSON → Request History Raw Data）。因此不能把这次历史成功运行当作本次攻击测试修改后的验收证据。

## 本次修订与静态验收

- Challenge 主分类为 `Web Security`，Tag 收敛为 `CSP`。
- 正文提供纯 Web 专项所需的 IP/端口入口，不再添加无意义的 DNS/hosts 说明。
- Question 调整为三个简短的 CSP 技术问题：`script-src`、`nonce` 和 `Nonce Reuse`；不把 Puppeteer、Cookie 属性或 WebSocket 消息名称当作独立考点。
- 当前 Challenge 包含 3 个 `kind: question` 和 1 个 `kind: flag`；三个 Question 均有标准答案和针对性 Hint。
- Challenge Writeup 已改为中文，说明真实请求与响应检查、nonce 获取、审阅提交、同源回调、请求历史取值、漏洞根因和修复建议。
- Writeup 明确纠正了 HttpOnly 的作用边界，且源码引用使用当前 `labs/cursed-stale-policy/challenge/backend/` 路径。
- Lab README 已缩减为运行与维护事实；实现细节和验收证据保留在本报告。

## CI 兼容性修复

原工作流把 Challenge 中所有 `answer` 字段直接与唯一 Flag 比较。加入 Question 后，该断言会错误地把 Question 标准答案也视为 Flag。

本分支已修改 `.github/workflows/cursed-stale-policy.yml`：

- 按 `~~~quiz` 分块解析 Quiz。
- 分别收集 `kind: question` 和 `kind: flag`。
- 要求每个 Quiz 都有答案。
- 要求至少存在一道 Question。
- 只将唯一 Flag Quiz 的答案与版本化 Manifest 比较。

当前 Challenge 文件的静态解析结果为 4 个 Quiz：3 个 Question、1 个 Flag；Flag 答案与 `flags/releases/0.1.0.json` 一致。工作流解析逻辑已针对当前结构进行静态检查。

**注意：** 上述真实浏览器 E2E 是 2026-12-09 的既有成功运行，早于本次 Challenge 文案和 CI 解析器修改。本分支尚未创建 PR，因此本次修改后的专属工作流还没有重新运行。需要在 PR CI 中再次执行完整构建与 E2E，才能将本次分支标记为最终验收通过。

## 结论

**靶机实现与真实攻击链：已有成功 E2E 证据。**

**Challenge 内容与 Writeup：本次已完成修订，静态核对通过。**

**本次分支的最终 CI 验收：等待 PR 工作流重新运行。**


## 原题公开 Writeup 与源码对照

已查阅以下公开资料：

- Infophreak：`https://infophreak.com/hacktheboo-2024-write-up/`
- X3ric：`https://x3ric.com/blog/posts/HackTheBox-Cursed-Stale-Policy-Challenge/`
- Bug Culture：`https://bugculture.io/writeups/web/csp`
- 原题公开源码副本：`https://github.com/ShundaZhang/CTF/tree/078d67d98b08a249890f3429bc24be33306db3d3/HackTheBoo_Compitition_2024/web/web_cursed_stale_policy`

多份独立解题记录一致采用：从公开 CSP/默认策略信息取得 nonce，将 nonce 放入审阅脚本，通过 WebSocket 触发 Bot，脚本读取 `document.cookie`，POST JSON 到 `/callback`，最后从 Request History 的 Raw Data 读取 Cookie/Flag。原题 Bot 明确将 Cookie 设置为 `httpOnly: false`。

因此，之前 TTP 测试改用 GET 请求读取自动附带的 Cookie Header 虽然能取到 Flag，但偏离了原题主要教学路径。本次测试脚本已改回 document.cookie + POST JSON 的预期方式；为适配当前 Bot 在 `domcontentloaded` 后关闭页面的实现，使用同步 XMLHttpRequest，确保请求在页面关闭前完成。该路径已由本次 PR 的真实 Chromium E2E 验证成功。

## 现实性判断

- CSP nonce 重用是现实存在的错误。研究论文 *The Nonce-nce of Web Security: An Investigation of CSP Nonces Reuse* 对 Tranco Top 50k 进行了测量，在 2,271 个使用 nonce CSP 的网站中观察到 598 个跨响应复用案例；研究还区分了服务端代码与 Web Cache 两类原因。论文：https://arxiv.org/abs/2309.07782
- 当前 TTP 实现与原题一致，属于服务端代码直接缓存完整 CSP Header 的情况；源码没有证明它是为了 CDN、多实例或性能优化。Writeup 已明确说明这一点，不编造后端设计动机。
- 管理员审核用户提交内容是现实业务模式，但当前 CTF 应用中的 Bot、Flag Cookie 和开放日志是为挑战目标服务的教学化组合。不能把整套流程宣称为真实生产系统的典型架构。
- Callback 对请求 Header 和 Body 的完整记录，以及向普通访客开放 Request History，是额外的信息泄露缺陷；它们是 Flag 交付通道，不是 CSP nonce 重用本身。

## 本次分支修改与待验证

- 测试脚本已从 GET + Cookie Header 读取改为原题路径：脚本读取 Cookie 后 POST JSON，测试从日志的 `data.cookies` 中核对本次实例 Flag。
- Challenge 保留三个问题：`script-src`、`nonce`、`Nonce Reuse`，以及一个独立 Flag。
- Writeup 增加 CSP/Nonce 基础、正确实现、Redis 缓存错误的准确解释、管理员审核场景、Cookie 读取机制和修复边界。
- Workflow 将检查 Question 数量固定为三道，并更新成功信息。
- **本次 PR 的 Docker 构建、启动健康检查和真实 Chromium E2E 均已通过。**


## 本次 PR 最终真实验收结果

- PR：[#271](https://github.com/10010100111000/AttackBoxModule/pull/271)
- 验收提交：`430fa6e0cf0834ee693cc00ed4bd65932477d816`
- 专属 E2E Run：[#48640053361](https://github.com/10010100111000/AttackBoxModule/actions/runs/48640053361)
- 通用 Lab Build/Health Run：[#48640053355](https://github.com/10010100111000/AttackBoxModule/actions/runs/48640053355)

### 通过的检查

1. 版本化 Flag 生成、同版本幂等性和 Manifest/镜像 Flag/Challenge Flag Quiz 一致性。
2. 目标镜像和独立攻击端镜像构建。
3. 目标容器启动与 Docker HEALTHCHECK。
4. 首页和 Guidelines 页面正常业务、导航、静态资源检查。
5. 首页与 Guidelines CSP nonce 重用验证。
6. 通过公开 WebSocket 提交审阅任务。
7. 真实 Chromium 管理员审阅流程执行带 nonce 的脚本。
8. 脚本通过 `document.cookie` 读取管理员 Flag Cookie，并 POST JSON 到 `/callback`。
9. Callback 将 JSON Body 保存到 Request History；攻击端从 `data.cookies` 取回本次实例的精确 Flag，并与 Manifest 值比较。

E2E 日志确认记录中包含 `method: POST`、`content-type: application/json` 和 `data.cookies`；Flag 由 GitHub Actions 自动遮蔽。测试最终输出：

`PASS: stale CSP nonce -> stored XSS -> cookie access -> POST callback JSON -> Request History`

### 最终结论

**原题预期的 document.cookie → POST JSON → Request History Raw Data 利用链，已在隔离环境中的真实 Chromium 浏览器端到端验证通过。**

靶机镜像构建、启动健康、正常业务和 Flag 一致性也全部通过。本次验收没有将历史 GET/Cookie Header 路径作为新实现的成功证据。

## 2026-12-17 主线发布审查补充

### 公开资料与难度校正

- 对照 HTB Challenge #811 的公开路径，以及 ngaihte、X3ric、Bug Culture 等独立解题记录：公开页面读取 CSP nonce → 发现刷新/跨页面后 nonce 不变 → 将 nonce 放入管理员审阅脚本 → Trigger Bot → 读取非 HttpOnly 管理员 Cookie → POST 到 `/callback` → Request History / WebSocket 日志取回 Flag。
- 原题公开描述与多份解题记录均将该题视为 Easy 难度。当前 Challenge 元数据原先写为 `hard`，与实际利用链复杂度不符；已修正为 `easy`。这只是题面元数据修正，不改变运行实现。
- 本题真正的安全缺陷是缓存了完整的 CSP Header，而不是 Redis、WebSocket 或 Puppeteer 本身。nonce 由 `crypto.randomBytes(16)` 生成，但第一次写入 `cachedCSPHeader` 后没有 TTL；后续首页、Guidelines 和审阅页面继续使用同一个 nonce。
- `httpOnly:false` 是本题通过 `document.cookie` 读取 Flag 的必要条件；它不是 nonce 重用漏洞的成因。Callback 对请求 Header 和 Body 的日志记录、公开 Request History/WebSocket 查询是额外的数据暴露面，不应与 CSP nonce 重用混为一个根因。
- 原题公开 payload 使用 `fetch`；当前 Bot 在 `domcontentloaded` 后立即关闭审阅页，因此当前独立玩家测试使用同步 XMLHttpRequest，确保 JSON POST 在页面关闭前完成。这是对现有 Bot 生命周期的测试适配，Cookie 读取和同源 POST 的教学路径保持一致。

### 当前审查分支与主线证据

- 当前审查分支中的 Challenge 文件、Lab 核心实现、独立攻击测试、业务 smoke、验证报告及专属 Workflow 与 main 对应文件 SHA 一致；本次仅将 Challenge 难度从 `hard` 修正为 `easy`。
- 专属真实浏览器 E2E：[#48640053361](https://github.com/10010100111000/AttackBoxModule/actions/runs/48640053361)，结论 success，验收提交 `430fa6e0cf0834ee693cc00ed4bd65932477d816`。
- 通用镜像构建/健康检查：[#48640053355](https://github.com/10010100111000/AttackBoxModule/actions/runs/48640053355)，结论 success，同一验收提交。
- 专属 E2E 日志确认：版本化 Flag 生成与幂等性、Manifest/烘焙 Cookie Flag/Flag Quiz 一致；目标与隔离攻击端镜像构建；真实 Chromium Worker 启动；首页/Guidelines 和 Vite 静态资源正常；跨页面 nonce 相同；公开 WebSocket 提交审阅任务；管理员浏览器执行 nonce-bearing 脚本；脚本通过 `document.cookie` 读取 Flag 并以 `POST application/json` 发送到 `/callback`；攻击端从 `data.cookies` 精确取回该实例 Flag。
- 最终日志明确输出：`PASS: stale CSP nonce -> stored XSS -> cookie access -> POST callback JSON -> Request History`。该测试没有把 Flag Manifest 注入目标或利用命令；Manifest 仅供攻击端断言。
- 由于运行实现、攻击脚本、业务 smoke 和 Workflow 与已通过的验收提交保持一致，本轮无需重复执行同一条昂贵的真实 Chromium E2E。难度字段修正不影响运行时行为。

### 审查结论

**Challenge 正文、入口、3 道 Question/Hint、Flag 映射、公开利用链与真实浏览器 E2E 均已核实；难度已从 Hard 修正为 Easy。Cursed Stale Policy 可标记为已完成。**
