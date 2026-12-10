# Cursed Stale Policy — Writeup

## 目标

本题的核心问题是 CSP nonce 被跨 HTTP 响应缓存并重复使用。利用者可以从公开页面获得仍然有效的 nonce，将带有该 nonce 的脚本提交给审阅功能。管理员浏览器随后在相同 CSP 策略下打开提交内容，使脚本得以执行。

脚本不需要通过 `document.cookie` 读取管理员 Cookie。它只需向同源回调路由发起请求，浏览器就会自动附带适用于该站点的 Cookie；应用又把完整请求头写入访客可读取的请求历史，因此可以从记录中取得 Flag。

## 1. 检查 CSP 响应头

访问首页并检查 HTTP 响应头：

```bash
$ curl -sS -D - -o /dev/null http://<靶机IP>:8000/
```

在响应头中找到 `Content-Security-Policy`，并查看其中的 `script-src` 指令。策略包含一个 nonce，格式类似：

```http
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-<NONCE_VALUE>'; ...
```

记录 `nonce-` 后面的值。后续构造脚本时，只使用 nonce 的实际值，不要把 `nonce-` 前缀一起放入 HTML 属性。

接着请求 Guidelines 页面：

```bash
$ curl -sS -D - -o /dev/null http://<靶机IP>:8000/guidelines
```

比较两次响应中的 `script-src`。可以发现两个不同页面响应使用了相同的 nonce。

正常情况下，nonce 应当为每个 HTML 响应独立生成，并且不可预测。跨响应复用会让先前公开的 nonce 在后续响应中继续有效，削弱 nonce 对内联脚本的授权边界。

## 2. 确认页面使用的 CSP 策略

返回首页。页面建立 WebSocket 连接后，会自动请求默认 CSP 策略，并将返回值填入 CSP 编辑区域。

可以在浏览器开发者工具的 Network 面板中查看 WebSocket Frames，观察页面请求和接收默认策略的过程。服务端返回的策略应与前面 HTTP 响应头中的策略一致。

关键点不是 WebSocket 本身存在漏洞，而是公开页面能够取得当前缓存的 CSP 策略；更重要的证据仍然是首页和 Guidelines 页面重复使用了相同 nonce。

## 3. 构造带有已知 nonce 的审阅内容

首页提供了 **Content for administrator review** 输入区域和 **Trigger Bot** 按钮。审阅内容会被保存，并在管理员审阅页面中加载。

将上一步从响应头取得的 nonce 填入下面脚本的 `NONCE_VALUE`：

```html
<script nonce="NONCE_VALUE">
  var request = new XMLHttpRequest();
  request.open('GET', '/callback?proof=review', false);
  request.send();
</script>
```

这里的 nonce 必须与目标当前 CSP 策略中的值完全一致。

将脚本放入 **Content for administrator review**，然后点击 **Trigger Bot**。

## 4. 理解脚本为什么能够执行

点击按钮后，前端通过 WebSocket 提交审阅内容。服务端将内容保存到 Redis，并把审阅任务加入队列。

独立的审阅 Worker 会启动浏览器，访问内部的 `/xss` 页面。该页面从 Redis 取出对应任务的内容，并将其作为 HTML 内容渲染。由于该页面也经过 CSP 中间件处理，因此响应继续使用缓存中的 CSP 策略。

提交脚本携带了从公开页面取得的 nonce，而管理员审阅页面使用的 CSP 又复用了同一个 nonce，所以浏览器允许该内联脚本执行。

脚本随后向同源的 `/callback` 发起请求。浏览器会自动为同源请求附带适用的 Cookie。这里不需要 JavaScript 读取 Cookie，也不依赖 `document.cookie`。

## 5. 从请求历史中取得 Flag

`/callback` 会把收到的请求方法、请求头、查询参数和请求时间写入 Redis 的请求历史。前端在审阅任务完成后会刷新 Request History。

在首页的 **Request History** 中打开刚才由脚本产生的请求记录，查看 **Headers**。其中的 `Cookie` 请求头包含管理员浏览器自动发送的 Flag Cookie。

从该请求头中提取 `flag` 的完整值，并将其提交到本题的 Flag Quiz。

注意：浏览器自动发送 Cookie 与 JavaScript 是否能够通过 `document.cookie` 读取 Cookie 是两回事。即使 Cookie 设置了 `HttpOnly`，浏览器仍会在符合条件的同源请求中自动发送它。本题利用的是服务端记录并向访客公开完整请求头的行为，不是通过 `document.cookie` 读取 Cookie。

## 漏洞根因

问题出在 CSP 策略的生成与缓存方式：

1. 首次请求时，应用使用 `crypto.randomBytes(16)` 生成 nonce，并将完整 CSP 策略保存到 Redis。
2. 后续请求只要 Redis 中存在 `cachedCSPHeader`，就直接返回已缓存的策略。
3. 缓存没有按响应重新生成 nonce，也没有为每个 HTML 响应提供独立授权值。
4. 因此，攻击者可以从普通页面响应中获得 nonce，并在管理员稍后访问的页面中继续使用它。

nonce 的设计目的，是让每个响应中的受信任内联脚本拥有独立授权值。把带 nonce 的策略长期缓存，会破坏这种一次性授权属性。

## 修复建议

- 为每个 HTML 响应生成新的、不可预测的 nonce。
- 确保响应 HTML 中的 nonce 属性与同一响应的 CSP Header 一一对应。
- 不要跨响应缓存包含固定 nonce 的 CSP Header 或 HTML；如需缓存页面，应在响应生成阶段安全地替换每次请求的 nonce。
- 不要向未授权访客开放包含敏感请求头的请求历史。记录请求时应删除或脱敏 `Cookie`、`Authorization` 等敏感 Header。
- 对管理员审阅功能进行隔离，并限制访客提交内容可以访问的资源和应用路由。

仅设置 Cookie 的 `HttpOnly` 不能修复本题的请求头日志泄露问题，因为浏览器仍会自动发送 Cookie。

## 关键实现位置

- `labs/cursed-stale-policy/challenge/backend/utils/redis.js`：生成并缓存 CSP 策略、保存审阅内容、记录回调请求。
- `labs/cursed-stale-policy/challenge/backend/middleware/cspMiddleware.js`：将缓存的 CSP 策略添加到页面响应。
- `labs/cursed-stale-policy/challenge/backend/views/xss.ejs`：将审阅内容作为 HTML 加载。
- `labs/cursed-stale-policy/challenge/backend/routes/websocket.js`：处理提交审阅任务、读取默认 CSP 和读取请求历史的消息。
- `labs/cursed-stale-policy/challenge/backend/workers/worker.js`：处理审阅队列并打开内部审阅页面。
- `labs/cursed-stale-policy/challenge/backend/bot/bot.js`：创建管理员审阅浏览器并设置 Flag Cookie。
- `labs/cursed-stale-policy/challenge/backend/routes/callback.js`：接收回调请求。
- `labs/cursed-stale-policy/challenge/frontend/src/modules/logHandler.js`：展示请求历史和请求头详情。

