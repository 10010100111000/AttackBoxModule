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
- 脚本向同源 `/callback` 发起请求。浏览器自动附带适用的 Cookie。
- `handleCallback()` 将请求头、查询参数等写入 Redis；公开的 `fetch_logs` 操作返回请求历史，前端可查看记录中的 Cookie 请求头。

### HttpOnly 说明

Bot 当前将 Flag Cookie 设置为 `httpOnly: false`，但现有真实利用链并不通过 `document.cookie` 读取 Cookie。测试 Payload 只发起同源 XMLHttpRequest；浏览器自动附带 Cookie，回调处理程序记录请求头。

因此，HttpOnly 缺失不是当前 Flag 利用链的必要条件，不应作为本题的核心 Question，也不能把它写成 nonce 重用漏洞成立的原因。

## 真实 CI 证据

历史 GitHub Actions 运行：

- Workflow：Cursed Stale Policy versioned Flag and real-browser E2E
- Run：[#48384018487](https://github.com/10010100111000/AttackBoxModule/actions/runs/48384018487)
- Job：`csp-real-browser-e2e`
- Job ID：`148589440141`
- 结果：**success**
- 时间：2026-12-09

该次运行成功完成：

1. 版本化 Flag 生成与同版本幂等性检查。
2. Manifest、镜像内 Flag 和 Challenge Flag 答案一致性检查。
3. 目标镜像和隔离攻击端镜像构建。
4. 首页/Guidelines 正常业务和静态资源 smoke。
5. 首页与 Guidelines nonce 重用检查。
6. 通过公开 WebSocket 提交带 nonce 的审阅内容。
7. 等待真实 Chromium 审阅任务执行。
8. 从 `/callback?proof=review` 的请求记录中取得浏览器自动发送的 Cookie，并与该次运行的精确 Flag 比对。

CI 日志中可见审阅浏览器实际请求 `/callback?proof=review`，随后 `update_logs` 返回了包含 Cookie Header 的请求记录。敏感 Flag 在日志中被 GitHub Actions 遮蔽。攻击端最终输出：

`PASS: stale CSP nonce -> stored XSS -> Puppeteer Chromium -> callback log -> exact Flag`

这证明当前 Lab 的真实攻击链不是只靠源码推测，已有隔离环境下的真实浏览器 E2E 证据。

## 本次修订与静态验收

- Challenge 主分类为 `Web Security`，Tag 收敛为 `CSP`。
- 正文提供纯 Web 专项所需的 IP/端口入口，不再添加无意义的 DNS/hosts 说明。
- Question 只围绕 CSP 响应头、`script-src` 和 nonce 重用；不把 Puppeteer、Cookie 属性或 WebSocket 消息名称当作玩家考点。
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
