# Cursed Stale Policy — Writeup

## 目标

本题考察 CSP（Content Security Policy）Nonce 重用，以及它如何使管理员审阅流程中的 Stored XSS 得以执行。服务器将包含随机 nonce 的完整 CSP Header 缓存在 Redis 中，导致不同页面响应重复使用同一个 nonce。访客可以从公开响应中取得该值，并将它放入提交给管理员审阅的内联脚本中。

管理员浏览器访问审阅页面时，响应仍使用相同 CSP 策略，因此注入脚本通过 CSP 检查。Bot 设置的 Flag Cookie 没有启用 HttpOnly，脚本可以读取 `document.cookie`，再将 Cookie 内容发送到同源 Callback。Callback 将 JSON 请求 Body 保存到 Request History，访客最终从记录中取得 Flag。

这条链包含不同的安全问题：Nonce 重用使脚本通过 CSP；Stored XSS 与 Cookie 读取造成敏感信息泄露。

## 1. CSP 与 Nonce 的工作原理

Content Security Policy（CSP）是浏览器执行的内容安全策略。服务器通常通过 `Content-Security-Policy` HTTP 响应头下发策略，告诉浏览器哪些来源的脚本、样式、图片和其他资源可以加载或执行。

例如：

```http
Content-Security-Policy: default-src 'self'; script-src 'self'
```

`default-src` 是未单独指定资源类型时使用的默认来源规则；`script-src` 则控制 JavaScript 的来源和执行权限。

有些页面需要执行内联脚本（Inline Script）。如果为了兼容这些脚本而使用 `'unsafe-inline'`，就会削弱 CSP 对 XSS 的防护。因此 CSP 提供了基于 nonce 的授权方式。

Nonce 是 *number used once* 的缩写。在 CSP 中，它是服务器生成的随机、不可预测的授权值，用来允许特定的内联脚本执行。例如响应头：

```http
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-RANDOM_VALUE'
```

对应 HTML：

```html
<script nonce="RANDOM_VALUE">
  initializeApplication();
</script>
```

浏览器会检查内联脚本的 nonce 属性是否与 CSP 中允许的 nonce 匹配。匹配的脚本可以执行；没有匹配授权值的内联脚本会被阻止。

Nonce 的安全性依赖两个条件：它必须不可预测，而且不同 HTML 响应必须独立生成。若多个响应重复使用同一个 nonce，攻击者就可能从自己能访问的页面取得该值，再用于管理员稍后访问的页面。

### 正常的后端实现

服务器应在生成每个 HTML 响应时创建 nonce，并将同一个值同时放入 CSP Header 和页面模板：

```javascript
const nonce = crypto.randomBytes(16).toString('base64');
const policy = `default-src 'self'; script-src 'self' 'nonce-${nonce}'`;

reply.header('Content-Security-Policy', policy);
req.nonce = nonce;
```

模板使用当前请求的 nonce：

```html
<script nonce="<%= nonce %>">
  initializeApplication();
</script>
```

可以缓存不包含 nonce 的静态策略配置，但不能把已经包含动态 nonce 的完整 Header 当成跨请求共享的固定值。若使用页面缓存或 CDN，也必须避免不同响应复用旧 nonce。

## 2. 检查 CSP 响应头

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

## 3. 确认页面使用的 CSP 策略

返回首页。页面建立 WebSocket 连接后，会自动请求默认 CSP 策略，并将返回值填入 CSP 编辑区域。

可以在浏览器开发者工具的 Network 面板中查看 WebSocket Frames，观察页面请求和接收默认策略的过程。服务端返回的策略应与前面 HTTP 响应头中的策略一致。

关键点不是 WebSocket 本身存在漏洞，而是公开页面能够取得当前缓存的 CSP 策略；更重要的证据仍然是首页和 Guidelines 页面重复使用了相同 nonce。

## 4. 构造带有已知 nonce 的审阅内容

首页提供了 **Content for administrator review** 输入区域和 **Trigger Bot** 按钮。审阅内容会被保存，并在管理员审阅页面中加载。

将上一步从响应头取得的 nonce 填入下面脚本的 `NONCE_VALUE`：

```html
<script nonce="NONCE_VALUE">
  var request = new XMLHttpRequest();
  request.open('POST', '/callback', false);
  request.setRequestHeader('Content-Type', 'application/json');
  request.send(JSON.stringify({ cookies: document.cookie }));
</script>
```

这里的 nonce 必须与目标当前 CSP 策略中的值完全一致。

将脚本放入 **Content for administrator review**，然后点击 **Trigger Bot**。

## 5. 理解脚本为什么能够执行

点击按钮后，前端通过 WebSocket 提交审阅内容。服务端将内容保存到 Redis，并把审阅任务加入队列。

独立的审阅 Worker 会启动浏览器，访问内部的 `/xss` 页面。该页面从 Redis 取出对应任务的内容，并将其作为 HTML 内容渲染。由于该页面也经过 CSP 中间件处理，因此响应继续使用缓存中的 CSP 策略。

提交脚本携带了从公开页面取得的 nonce，而管理员审阅页面使用的 CSP 又复用了同一个 nonce，所以浏览器允许该内联脚本执行。

脚本随后读取 `document.cookie`，并通过同源 POST 将 Cookie 字符串放入 JSON Body。这里能够读取 Cookie，是因为 Bot 创建 Flag Cookie 时设置了 `httpOnly: false`。如果设置 HttpOnly，JavaScript 就不能通过 `document.cookie` 读取它。

## 6. 从请求历史中取得 Flag

`/callback` 会把收到的请求方法、请求头、查询参数和请求时间写入 Redis 的请求历史。前端在审阅任务完成后会刷新 Request History。

在首页的 **Request History** 中打开刚才产生的 POST 请求记录，查看 **JSON Body** 或 **Raw Data**。Callback 将请求 Body 保存为日志数据，其中 `cookies` 字段包含管理员浏览器的 Cookie 字符串。从中提取 `flag` 的完整值，并提交到本题的 Flag Quiz。

这里的关键是 HttpOnly 的安全边界：它阻止 JavaScript 通过 `document.cookie` 读取 Cookie，但不阻止浏览器自动发送 Cookie。本题使用的是 `document.cookie` 读取路径，因此 Bot 的 Flag Cookie 必须是非 HttpOnly。

## 7. 漏洞根因

问题出在 CSP 策略的生成与缓存方式：

1. 首次请求时，应用使用 `crypto.randomBytes(16)` 生成 nonce，并将完整 CSP 策略保存到 Redis。
2. 后续请求只要 Redis 中存在 `cachedCSPHeader`，就直接返回已缓存的策略。
3. 缓存没有按响应重新生成 nonce，也没有为每个 HTML 响应提供独立授权值。
4. 因此，攻击者可以从普通页面响应中获得 nonce，并在管理员稍后访问的页面中继续使用它。

nonce 的设计目的，是让每个响应中的受信任内联脚本拥有独立授权值。把带 nonce 的策略长期缓存，会破坏这种一次性授权属性。


## 缓存设计与现实场景

Redis 在该应用中用于共享审阅任务、请求历史和其他跨进程状态。使用 Redis 本身是合理的；错误在于把带有每响应动态 nonce 的完整 CSP Header 当作长期共享配置。

当前源码能够证明应用缓存了完整 Header，且没有设置过期时间，但没有提供这一缓存策略的业务需求说明，也没有证据证明它是为了多实例部署或性能优化。因此，不能把“为了多实例扩展”写成已证实的开发动机。更准确地说，这是一个刻意保留的错误缓存实现，用来模拟动态安全策略与共享缓存之间的生命周期冲突。

管理员审核用户提交内容的业务模式则具有现实基础，例如工单、评论审核、内容管理和安全报告平台。真实系统应隔离审阅浏览器，并限制它访问的资源和权限。

## 8. 修复建议

- 为每个 HTML 响应生成新的、不可预测的 nonce。
- 确保响应 HTML 中的 nonce 属性与同一响应的 CSP Header 一一对应。
- 不要跨响应缓存包含固定 nonce 的 CSP Header 或 HTML；如需缓存页面，应在响应生成阶段安全地替换每次请求的 nonce。
- 不要向未授权访客开放管理员审阅产生的请求历史。记录请求时应删除或脱敏 `Cookie`、`Authorization` 等敏感 Header 和 Body 字段。
- 对管理员审阅功能进行隔离，并限制访客提交内容可以访问的资源和应用路由。

`HttpOnly` 可以阻止脚本通过 `document.cookie` 读取 Cookie，但不能修复 CSP nonce 重用或 Stored XSS 本身；它是纵深防御的一部分，不能替代对脚本执行和审阅隔离的修复。

## 9. 关键实现位置

- `labs/cursed-stale-policy/challenge/backend/utils/redis.js`：生成并缓存 CSP 策略、保存审阅内容、记录回调请求。
- `labs/cursed-stale-policy/challenge/backend/middleware/cspMiddleware.js`：将缓存的 CSP 策略添加到页面响应。
- `labs/cursed-stale-policy/challenge/backend/views/xss.ejs`：将审阅内容作为 HTML 加载。
- `labs/cursed-stale-policy/challenge/backend/routes/websocket.js`：处理提交审阅任务、读取默认 CSP 和读取请求历史的消息。
- `labs/cursed-stale-policy/challenge/backend/workers/worker.js`：处理审阅队列并打开内部审阅页面。
- `labs/cursed-stale-policy/challenge/backend/bot/bot.js`：创建管理员审阅浏览器并设置 Flag Cookie。
- `labs/cursed-stale-policy/challenge/backend/routes/callback.js`：接收回调请求。
- `labs/cursed-stale-policy/challenge/frontend/src/modules/logHandler.js`：展示请求历史和请求头详情。

