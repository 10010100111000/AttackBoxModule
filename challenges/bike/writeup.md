# Bike — Writeup

## 目标与初始入口

本题使用 TTP 对 HTB Bike 的重建环境。公开资料确认原题使用 Node.js、Express 和 Handlebars，并通过邮件订阅表单触发服务端模板注入；当前 TTP 镜像固定使用 Node.js 20、Express 4.18.2 和 Handlebars 4.1.1。公开资料没有确认原题的 Node.js 精确版本，也没有找到可核实的原始应用源码，因此不要把当前仓库的 `server.js` 当作 HTB 原始源码。

访问题面给出的 HTTP 入口：

```bash
curl -i http://<TARGET>:80/
```

页面处于建设中状态，提供一个邮件通知表单。先按正常业务提交一个普通邮箱地址：

```bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email=analyst@example.test'
```

应用会把提交值显示在响应页面中。此时只能确认表单接受并回显输入，不能仅凭回显就断定存在 SSTI；下一步要确认服务器是否把输入当作模板源码处理。

## 从解析错误识别模板引擎

向同一个字段提交模板探测字符串：

```bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email={{7*7}}'
```

当前实现会返回 HTTP 500，并将模板解析异常堆栈放入响应正文。堆栈中出现 Handlebars 的 parser/compiler 路径，这使我们能够识别实际使用的模板引擎。

这里有一个容易误解的细节：**Handlebars 不会像 Jinja2 那样计算 `{{7*7}}` 并返回 `49`**。Handlebars 是以 Mustache 为基础的逻辑轻量模板引擎，这种算术表达式不符合它的语法，因此解析器会报错。这个错误不是“乘法计算失败”，而是模板解析阶段拒绝了不符合语法的表达式。错误堆栈中暴露的模块路径和解析器名称，才是这一步有价值的发现。

## 为什么输入会进入模板解析器

关键不在于普通的 HTML 回显，而在于服务端如何构造模板。当前实现的 `labs/bike/server.js` 中，`render(email)` 先把用户输入插入模板字符串，再把整个字符串交给 Handlebars：

```javascript
const resultHtml = hasEmail
  ? `<p class="result">We will contact you at: ${email}</p>`
  : '';

const tpl = `... ${resultHtml} ...`;
return handlebars.compile(tpl)({});
```

这里的 `email` 不是作为模板上下文中的普通数据传入，而是已经成为待编译的模板源码的一部分。于是，用户输入中的 `{{...}}` 会被 Handlebars 当作模板语法解析。

这与安全的模板渲染方式有本质区别。安全做法是保持模板源码固定，再把用户输入作为上下文数据传入，例如：

```javascript
const tpl = handlebars.compile(
  '<p class="result">We will contact you at: {{email}}</p>'
);
return tpl({ email });
```

在这种模式下，`email` 是数据值，而不是模板源码。Handlebars 默认会对 `{{email}}` 输出的 HTML 特殊字符进行转义。HTML 转义并不能修复“把用户输入拼进模板源码”这一类问题，因为攻击者输入在转义机制介入前就已经被当作模板程序解析。

## Handlebars 旧版本的对象访问问题

仅仅让用户输入进入模板源码，说明了 SSTI 的注入点；要从模板语法进一步到达 JavaScript 执行，还需要理解当前使用的 Handlebars 版本。

本镜像固定使用 Handlebars 4.1.1。GitHub Advisory GHSA-q42p-pg8m-cqh6 将 Handlebars 4.1.1 列入受影响范围；Handlebars 4.1.2 的官方 Release Notes 明确记录了通过 `lookup` helper 阻止 RCE 的修复，并说明通过 `{{lookup obj "constructor"}}` 访问构造器不再允许。

这条利用链的关键是 JavaScript 中的构造器关系：

- JavaScript 函数本身也是对象。
- 函数对象的 `constructor` 指向 `Function` 构造器。
- `Function` 构造器可以根据传入的字符串创建新的 JavaScript 函数。
- 旧版 Handlebars 对模板可访问的原型方法/属性限制不足，允许利用 `lookup` 访问到这条构造器路径。

当前利用模板使用 `#with`、`#each`、`split`、`pop` 和 `push` 等内置 helper，把字符串方法、构造器和要执行的函数体组织到可调用的参数路径中。最关键的访问点是：

```handlebars
{{this.push (lookup string.sub "constructor")}}
```

这不是 Handlebars 自己提供了一个 shell helper，而是模板通过旧版对象访问行为拿到了 JavaScript 的函数构造能力。随后，构造器接收一段函数体并创建可执行函数。

## 为什么不能直接使用 require

第一次尝试时，如果在动态创建的函数体中直接调用 CommonJS 的 `require`，响应会出现：

```text
ReferenceError: require is not defined
```

这不是因为 Node.js 没有模块加载器，而是因为 `require` 并不是全局变量。Node.js 执行 CommonJS 文件时，会把模块代码包装在一个函数中；`require` 是该包装函数提供的局部参数。

而 JavaScript 的 `Function` 构造器创建的函数不会继承创建位置的词法作用域，它只在全局作用域中执行。因此，新函数无法直接访问原始 CommonJS 模块包装器中的局部 `require`。

Node.js 的 `process` 对象可以访问当前主模块；当前靶机使用的 CommonJS 环境允许通过 `process.mainModule.require` 调用该模块的加载器。于是利用链可以改为：

```javascript
process.mainModule.require('child_process')
```

这一步把模板注入提升为 Node.js 模块能力访问。

## 从模板执行到系统命令

Node.js 的 `child_process` 是用于创建子进程的核心模块。利用链通过它调用系统命令。仓库提供的独立 HTTP 利用脚本会先检查执行身份，再读取目标 Flag：

```bash
python3 exploit.py --url http://<TARGET>:80
```

脚本通过 HTTP POST 把 Handlebars 模板发送到公开表单，不会登录 SSH，也不会访问 Docker Socket、目标容器文件系统挂载或其他管理接口。

先看命令执行身份。脚本执行 `id -un`，当前目标返回的身份是：

```text
root
```

这与容器启动方式一致：`labs/bike/start.sh` 最后直接执行 `node /root/Backend/server.js`，Dockerfile 没有切换到非特权 `USER`，因此 Node.js Web 服务本身以 root 身份运行。命令执行直接继承该身份；这不是先获得普通用户再进行 Linux 本地提权。

确认执行身份后，脚本通过同一条模板执行链读取目标 Flag，并把响应内容输出到终端。将取得的完整值提交到题目即可。

## 漏洞根因与修复

这条链由两个相互关联、但不应混为一谈的问题构成：

1. **应用层模板注入**：应用把不可信的 `email` 输入拼进模板源码，再调用 `Handlebars.compile()`。即使更换模板引擎，这种设计仍然不安全。
2. **旧版 Handlebars 对象访问限制不足**：4.1.1 允许通过 `lookup` helper 触及构造器访问路径，使模板表达式能够进一步构造 JavaScript 函数。升级到修复版本可以关闭这条特定利用路径，但不能替代修复应用层的模板源码拼接。

合理的修复方式是：

- 模板源码必须由应用控制并保持固定；用户输入只能作为渲染上下文中的数据。
- 升级 Handlebars 至修复版本，并保持原型属性/方法访问限制，不要为了兼容旧模板而重新开放危险的访问选项。
- 不要把完整异常堆栈返回给客户端；对外返回通用错误，在服务端日志中保留必要诊断信息。
- Web 应用不应以 root 身份运行。即使其他漏洞导致命令执行，也应通过独立低权限账户、最小文件权限和必要的进程/网络隔离限制影响范围。
- 不要把 Handlebars 当作执行不可信模板的安全沙箱。若业务确实需要用户自定义模板，应使用独立隔离环境、最小化上下文，并限制 CPU、内存、文件系统和网络访问。

## 参考资料

- haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
- Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
- GitHub Advisory Database, *GHSA-q42p-pg8m-cqh6 — Prototype Pollution in handlebars*: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
- Handlebars, *Release Notes*: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
- Handlebars, *Security*: https://handlebarsjs.com/guide/security.html
- Node.js, *Modules: CommonJS modules*: https://nodejs.org/api/modules.html
- MDN, *Function constructor*: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/Function
