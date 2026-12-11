# Bike Web — Writeup

## 目标与入口

本题直接从公开 Web 页面开始。目标使用 HTTP 服务，入口为：

\`\`\`bash
curl -i http://<TARGET>:80/
\`\`\`

页面显示 Bike 仍在建设中，并提供一个邮件通知表单。先提交普通邮箱地址，确认表单的正常行为：

\`\`\`bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email=analyst@example.test'
\`\`\`

响应页面会显示提交的邮箱地址。单纯回显输入并不能证明存在 Server-Side Template Injection（SSTI）；关键是确认输入值在服务端被当成普通数据，还是被当成模板源码再次解析。

## 识别 Handlebars

向同一个字段提交模板表达式：

\`\`\`bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email={{7*7}}'
\`\`\`

当前靶机返回 HTTP 500，响应中包含 Handlebars parser/compiler 的异常堆栈。堆栈路径包含 \`handlebars/dist/cjs/handlebars/compiler\`，因此可以识别服务端使用的模板引擎。

这里需要注意：Handlebars 不支持 Jinja2 风格的算术表达式求值。当前靶机中的 \`{{7*7}}\` 不会计算并返回 \`49\`；它会触发模板解析错误。这个错误的价值在于暴露了模板解析器的模块路径，而不是完成了一次乘法运算。错误堆栈能帮助识别引擎，但不应把“出现解析错误”当成所有 Handlebars 应用都必然具有的通用检测方式。

## 为什么用户输入会成为模板源码

当前实现的核心逻辑位于 \`labs/bike/server.js\` 的 \`render(email)\`：

\`\`\`javascript
const resultHtml = hasEmail
  ? \`<p class="result">We will contact you at: \${email}</p>\`
  : '';

const tpl = \`... \${resultHtml} ...\`;
return handlebars.compile(tpl)({});
\`\`\`

这里的顺序非常重要：

1. 服务端先把用户提交的 \`email\` 拼接进模板字符串。
2. 拼接完成后，整个字符串才交给 \`handlebars.compile()\`。
3. 因此，用户输入中的 \`{{...}}\` 已经处于模板源码内部，会被 Handlebars 当成模板表达式解析。

这与“先编译固定模板，再把用户数据传给模板”完全不同。安全的写法应当让模板源码保持固定：

\`\`\`javascript
const tpl = handlebars.compile(
  '<p class="result">We will contact you at: {{email}}</p>'
);
return tpl({ email });
\`\`\`

在这种写法中，\`email\` 是传入模板上下文的数据，不会重新成为模板源码。Handlebars 对普通表达式输出的 HTML 字符会进行转义，但 HTML 转义不能修复把用户输入提前拼入模板源码的问题，因为输入已经在编译阶段被解释。

## Handlebars 的对象访问与 Function 构造器

当前镜像固定使用 Handlebars 4.1.1。该版本处于 GHSA-q42p-pg8m-cqh6 的受影响范围。Handlebars 4.1.2 的 Release Notes 记录了对通过 \`lookup\` helper 访问 \`constructor\` 并导致 RCE 的修复。

利用链需要理解几个 JavaScript 和 Handlebars 概念：

- JavaScript 中函数也是对象，函数对象具有 \`constructor\` 属性。
- 对函数对象访问 \`constructor\`，可以到达 JavaScript 的 \`Function\` 构造器。
- \`Function\` 构造器接收字符串形式的函数体，并创建一个新的 JavaScript 函数。
- Handlebars 的内置 \`lookup\` helper 可以按属性名查找对象属性；旧版本对原型链上的危险属性限制不足，使模板可以触及构造器访问路径。
- Handlebars 的 \`with\` 和 \`each\` helper 会改变模板执行时的上下文。其运行时对函数上下文的处理，以及模板中可调用的 JavaScript 方法，可以被组合起来构造并调用函数。

核心属性访问发生在：

\`\`\`handlebars
{{this.push (lookup string.sub "constructor")}}
\`\`\`

这里的 \`string.sub\` 是字符串方法对应的函数对象；对它使用 \`lookup\` 查找 \`constructor\`，取得的是 JavaScript 的 \`Function\` 构造器。这个过程不是 Handlebars 自己提供了 shell 功能，而是模板借助旧版本的属性访问行为越过了原本预期的模板数据边界。

完整 Payload 中的 \`push\`、\`pop\`、\`with\`、\`each\` 和 \`apply\` 并不是互不相关的字符串操作。它们共同整理模板上下文：将 Function 构造器放入迭代上下文，将待执行的函数体字符串放入参数列表，再通过 \`apply\` 在当前上下文中调用构造器。Handlebars 的函数上下文求值机制使这条链最终能够执行构造出的函数。

因此，不能把这条漏洞简单概括为“模板中能访问 constructor”。真正的利用需要同时满足：用户输入被编译为模板源码、旧版 Handlebars 允许危险属性访问，以及模板 helper 的上下文调用行为能够把构造器和函数体组合起来。

## 为什么直接调用 require 会失败

先尝试在动态函数中直接使用 CommonJS 的 \`require\`，当前靶机会返回：

\`\`\`text
ReferenceError: require is not defined
\`\`\`

这不是因为 Node.js 没有模块加载器。\`require\` 并不是 Node.js 的全局变量；在 CommonJS 模块中，它由 Node.js 的模块包装函数作为局部参数提供。

JavaScript 的 \`Function\` 构造器创建的新函数不会捕获创建位置的词法作用域。因此，即使创建这个函数的代码位于一个 CommonJS 模块中，新函数也不能直接读取该模块包装函数的局部 \`require\`。

当前 Node.js CommonJS 环境中，可以通过全局的 \`process\` 对象访问主模块，并使用其模块加载器：

\`\`\`javascript
process.mainModule.require('child_process')
\`\`\`

\`process.mainModule\` 在较新的 Node.js 中已经弃用，但在当前重建环境的 Node.js 20 CommonJS 运行时仍可用于这条复现链。这里不是通过浏览器全局对象加载模块，而是从 Node.js 进程对象找到主模块，再调用主模块的 \`require\`。

## 从模板执行到命令执行

Node.js 的 \`child_process\` 模块提供创建子进程的能力。当前利用脚本将命令放入模板构造出的函数体中，再由目标 Web 进程执行。

使用仓库中的独立利用脚本：

\`\`\`bash
python3 exploit.py --url http://<TARGET>:80
\`\`\`

脚本通过 HTTP POST 将 Handlebars 模板发送到公开表单，先执行 \`id -un\`，再读取目标 Flag。它不需要 SSH 登录，也不依赖容器管理接口。

执行身份检查的响应中，\`id -un\` 返回：

\`\`\`text
root
\`\`\`

这是因为当前容器启动脚本 \`labs/bike/start.sh\` 最后直接执行：

\`\`\`bash
exec node /root/Backend/server.js
\`\`\`

Dockerfile 没有切换到非特权用户，因此 Node.js Web 服务本身就是以 root 身份运行。SSTI 取得的命令执行权限直接继承 Web 进程的身份；这里没有先取得普通用户再进行 Linux 本地提权的阶段。

随后，利用脚本通过同一条执行链读取 \`/root/flag.txt\`，将响应中的完整 Flag 提交到题目即可。

## 漏洞根因与修复

本题的影响由两个不同层面共同构成：

1. **应用层 SSTI 根因**：服务端把不可信的 \`email\` 输入拼接进模板源码，再调用 \`Handlebars.compile()\`。只升级模板引擎并不能替代修复这个数据/代码边界错误。
2. **旧版 Handlebars 的危险对象访问**：Handlebars 4.1.1 允许模板利用 \`lookup\` 和原型链访问到构造器，结合 helper 上下文调用行为构造 JavaScript 函数。Handlebars 4.1.2 修复了这条特定 RCE 路径。

合理的修复方式：

- 保持模板源码固定，只将用户输入作为渲染上下文的数据传入。
- 升级 Handlebars 到包含相关安全修复的版本，不要重新开放危险的原型属性/方法访问选项。
- 不要把完整异常堆栈返回给客户端；对外返回通用错误，在服务端日志中保留诊断信息。
- Web 应用不应以 root 身份运行。即使其他漏洞导致命令执行，也应通过独立低权限账户、最小文件权限和必要的进程/网络隔离限制影响。
- 不要把 Handlebars 当作执行不可信模板的安全沙箱。

## 参考资料

- haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
- Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
- Mahmoud Gamal, *Handlebars template injection and RCE in a Shopify app*: https://mahmoudsec.blogspot.com/2019/04/handlebars-template-injection-and-rce.html
- HackTricks, *Server-Side Template Injection — Handlebars*: https://book.hacktricks.xyz/pentesting-web/ssti-server-side-template-injection
- GitHub Advisory Database, *GHSA-q42p-pg8m-cqh6*: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
- Handlebars, *Release Notes*: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
- Handlebars, *Security*: https://handlebarsjs.com/guide/security.html
- Node.js, *Modules: CommonJS modules*: https://nodejs.org/api/modules.html
- MDN, *Function constructor*: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/Function
