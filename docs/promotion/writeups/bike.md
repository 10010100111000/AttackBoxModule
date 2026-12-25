# HTB Bike 靶机实战：Handlebars SSTI 如何拿到 root 权限

一个看起来再普通不过的邮件订阅表单，为什么能变成服务器命令执行入口？

Bike 的突破口不在登录页面，也不在 SSH，而在服务端处理邮箱输入的方式：用户输入被放进 Handlebars 模板源码，再交给模板引擎编译。配合旧版 Handlebars 的对象访问行为，攻击者能够从模板表达式走到 Node.js 命令执行。

本文使用 TryToPwn 的 Bike 重建环境进行分析，先从 Web 表单入手，再结合关键代码解释完整利用链。你也可以在 [TryToPwn](https://trytopwn.com/) 的隔离靶机环境中自行练习。

**环境要点**：HTTP 80/tcp；Node.js、Express 4.18.2、Handlebars 4.1.1。SSH 22/tcp 仅提供可枚举的 banner，并不是本题的登录突破口。

## 1. 访问目标：从邮件表单开始

本题直接提供 HTTP 入口，服务监听在 80/tcp。访问平台提供的地址：

```bash
curl -i http://<TARGET>:80/
```

页面显示 Bike 网站仍在建设中，并提供邮件通知表单。提交普通邮箱地址，确认表单的正常行为：

```bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email=analyst@example.test'
```

响应页面会显示提交的邮箱地址。单纯回显输入并不能证明存在 Server-Side Template Injection（SSTI）；需要进一步确认服务端是否把用户输入当作模板源码解析。

## 2. 模板注入探测：先识别引擎

向同一个字段提交模板表达式：

```bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email={{7*7}}'
```

在当前构建的异常处理逻辑下，非法模板会导致 HTTP 500，并可能在响应中暴露 Handlebars parser/compiler 的异常堆栈。堆栈路径包含 `handlebars/dist/cjs/handlebars/compiler`，因此可以识别服务端使用的模板引擎。

Handlebars 不支持 Jinja2 风格的算术表达式求值。当前靶机中的 `{{7*7}}` 不会计算并返回 `49`；它会触发模板解析错误。这个错误的价值在于暴露了模板解析器的模块路径，而不是完成了一次乘法运算。

## 3. 漏洞根因：用户输入被编译成模板

当前实现的核心逻辑位于 `labs/bike/server.js` 的 `render(email)`：

```javascript
const resultHtml = hasEmail
  ? \`<p class="result">We will contact you at: \${email}</p>\`
  : '';

const tpl = \`... \${resultHtml} ...\`;
return handlebars.compile(tpl)({});
```

服务端先把用户提交的 `email` 拼接进模板字符串，之后才调用 `handlebars.compile()`。因此，用户输入中的 `{{...}}` 已经处于模板源码内部，会被 Handlebars 当成模板表达式解析。

安全的写法应当让模板源码保持固定，再把用户输入作为数据传给模板：

```javascript
const tpl = handlebars.compile(
  '<p class="result">We will contact you at: {{email}}</p>'
);
return tpl({ email });
```

在这种写法中，`email` 是模板上下文的数据，不会重新成为模板源码。HTML 转义不能修复把用户输入提前拼进模板源码的问题，因为输入已经在编译阶段被解释。

## 4. 从模板表达式到 JavaScript Function

当前镜像固定使用 Handlebars 4.1.1。该版本处于 GHSA-q42p-pg8m-cqh6 的受影响范围。Handlebars 4.1.2 的 Release Notes 记录了对通过 `lookup` helper 访问 `constructor` 并导致 RCE 的修复。

JavaScript 中函数也是对象，函数对象具有 `constructor` 属性。访问函数对象的 `constructor` 可以到达 JavaScript 的 `Function` 构造器。该构造器接收字符串形式的函数体，并创建一个新的 JavaScript 函数。

当前利用链的关键属性访问是：

```handlebars
{{this.push (lookup string.sub "constructor")}}
```

`string.sub` 是字符串方法对应的函数对象；`lookup` helper 按属性名查找它的 `constructor`，取得 JavaScript 的 `Function` 构造器。旧版 Handlebars 对原型链危险属性的访问限制不足，使模板可以触及这条构造器路径。

完整 Payload 还组合了 `with`、`each`、`push`、`pop` 和 `apply`。这些 helper 和方法共同整理模板上下文：把 Function 构造器放入迭代上下文，把函数体字符串放入参数列表，再通过 `apply` 在当前上下文中调用构造器。Handlebars 的函数上下文求值行为使构造出的函数能够在模板渲染过程中执行。

这不是 Handlebars 提供了 shell helper，而是模板通过旧版本的原型属性访问和上下文调用行为，把 JavaScript 函数构造能力暴露了出来。单独读取 `constructor` 并不等于完成命令执行；上下文切换和函数调用链同样重要。

## 5. Node.js 模块加载：为什么不能直接调用 require

在动态创建的函数体中直接调用 CommonJS 的 `require`，该类动态函数中直接使用局部模块变量会出现：

```text
ReferenceError: require is not defined
```

`require` 并不是 Node.js 的全局变量。在 CommonJS 模块中，它由 Node.js 的模块包装函数作为局部参数提供。

JavaScript 的 `Function` 构造器创建的新函数不会捕获创建位置的词法作用域。因此，新函数不能直接读取原始 CommonJS 模块包装函数中的局部 `require`。

当前 Node.js CommonJS 环境中，可以通过全局的 `process` 对象访问主模块，并使用其模块加载器：

```javascript
process.mainModule.require('child_process')
```

`process.mainModule` 在较新的 Node.js 中已经弃用，但在当前重建环境的 Node.js 20 CommonJS 运行时仍可用于这条复现链。通过主模块的 `require`，模板构造出的函数可以加载 Node.js 内置的 `child_process` 模块。

## 6. 命令执行与 Flag

在获得授权的隔离环境中，可从仓库根目录使用随靶机提供的利用脚本：

```bash
python3 labs/bike/exploit.py --url http://<TARGET>:80
```

脚本通过 HTTP POST 把 Handlebars 模板发送到公开表单。它先执行 `id -un`，再读取目标 Flag。

如果利用链成功，按当前 Web 进程权限，`id -un` 应返回：

```text
root
```

这是因为当前容器启动脚本 `labs/bike/start.sh` 最后直接执行：

```bash
exec node /root/Backend/server.js
```

Dockerfile 没有切换到非特权用户，因此 Node.js Web 服务本身以 root 身份运行。SSTI 取得的命令执行权限直接继承 Web 进程的身份；这里没有先取得普通用户再进行 Linux 本地提权的阶段。

利用脚本通过同一条执行链读取 `/root/flag.txt`。将响应中的完整 Flag 提交到题目即可。

## 7. 复盘：漏洞链与修复

本题的影响由两个不同层面共同构成：

1. **应用层 SSTI 根因**：服务端把不可信的 `email` 输入拼接进模板源码，再调用 `Handlebars.compile()`。只升级模板引擎并不能替代修复这个数据/代码边界错误。
2. **旧版 Handlebars 的危险对象访问**：Handlebars 4.1.1 允许模板利用 `lookup` 和原型链访问构造器，结合 helper 上下文调用行为构造 JavaScript 函数。Handlebars 4.1.2 修复了这条特定 RCE 路径。

合理的修复方式：

- 保持模板源码固定，只将用户输入作为渲染上下文的数据传入。
- 升级 Handlebars 到包含相关安全修复的版本，不要重新开放危险的原型属性/方法访问选项。
- 不要把完整异常堆栈返回给客户端；对外返回通用错误，在服务端日志中保留诊断信息。
- Web 应用不应以 root 身份运行。即使其他漏洞导致命令执行，也应通过独立低权限账户、最小文件权限和必要的进程/网络隔离限制影响。
- 不要把 Handlebars 当作执行不可信模板的安全沙箱。

## 延伸阅读

- haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
- Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
- Mahmoud Gamal, *Handlebars template injection and RCE in a Shopify app*: https://mahmoudsec.blogspot.com/2019/04/handlebars-template-injection-and-rce.html
- HackTricks, *Server-Side Template Injection — Handlebars*: https://book.hacktricks.xyz/pentesting-web/ssti-server-side-template-injection
- GitHub Advisory Database, *GHSA-q42p-pg8m-cqh6*: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
- Handlebars, *Release Notes*: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
- Handlebars, *Security*: https://handlebarsjs.com/guide/security.html
- Node.js, *Modules: CommonJS modules*: https://nodejs.org/api/modules.html
- MDN, *Function constructor*: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/Function


---

*说明：文中代码路径、依赖和攻击机制依据 TryToPwn 当前重建源码整理；命令示例供隔离环境复现，本文不把未经重新运行的终端结果冒充新实测。*
