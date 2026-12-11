# Bike — 既有 Lab 复审记录

## 审查快照

- Lab slug：`bike`
- 审查基线：`main`，`94e0bcd7b6a312bc512871b404b85434a13910dd`
- 首次引入实际 Lab 实现：`7fad2dccbbc773212939d997b41415ccb02d30cc`，2026-11-15 12:57:23 UTC
- 后续目录迁移：`59e0f56fb18c51f59a0ffff35902061d80f977ea`，将原 `challenges/startpoint/bike` 移至 `labs/bike`
- 原制作验收 PR：[#45](https://github.com/10010100111000/AttackBoxModule/pull/45)，已合并
- 本次复审分支：`review/bike`
- 本次复审 PR：[#274](https://github.com/10010100111000/AttackBoxModule/pull/274)，Draft，未合并
- 本次只处理 Bike，不修改其他 Lab。

## 原题资料与复现边界

已查阅以下公开资料：

1. haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
2. Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
3. HTB 官方论坛讨论：https://forum.hackthebox.com/t/starting-point-bike/257565
4. Mahmoud Gamal, *Handlebars template injection and RCE in a Shopify app*: https://mahmoudsec.blogspot.com/2019/04/handlebars-template-injection-and-rce.html
5. HackTricks, *Server-Side Template Injection — Handlebars*: https://book.hacktricks.xyz/pentesting-web/ssti-server-side-template-injection
6. GitHub Advisory Database, GHSA-q42p-pg8m-cqh6: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
7. Handlebars Release Notes: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
8. Node.js CommonJS Modules: https://nodejs.org/api/modules.html
9. MDN Function constructor: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/Function

公开资料确认原题的核心路径：Node.js / Express 服务、Handlebars 模板引擎、邮件表单、模板注入探测、通过旧版对象访问行为取得 Function 构造器、使用 Node.js 模块加载器调用 child_process，并以 Web 服务进程身份执行命令。公开资料没有确认原题 Node.js 的精确版本，也没有找到可核实的原始应用源码。

当前 `labs/bike/server.js` 是基于公开行为重建的 TTP 实现，不是 HTB 原题源码。当前 TTP 使用 Node.js 20、Express 4.18.2、Handlebars 4.1.1。页面样式、健康检查、随机 TTP Flag、容器启动方式属于 TTP 重建/教学设计。

## 当前实现核查

| 文件/组件 | 当前事实 | 审查结论 |
|---|---|---|
| `labs/bike/Dockerfile` | Node.js 20 Bookworm slim；安装 OpenSSH/tini；暴露 22/80；复制 root Flag；无 USER 指令 | Web 进程以 root 启动；只允许隔离运行 |
| `labs/bike/package.json` | Express 4.18.2、Handlebars 4.1.1 | Handlebars 4.1.1 位于 GHSA-q42p-pg8m-cqh6 受影响范围 |
| `labs/bike/server.js` | `POST /` 接收 `email`；`render(email)` 将输入插入模板字符串后执行 `handlebars.compile(tpl)({})`；异常时返回 `error.stack` | SSTI 源码拼接是直接根因；堆栈回显提供模板引擎指纹，也造成信息泄露 |
| `labs/bike/start.sh` | 启动 sshd 后直接 `exec node /root/Backend/server.js` | Node 进程继承 root 身份；没有独立本地提权阶段 |
| `labs/bike/sshd_config` | 22 端口开放，但密码、公钥、交互式认证均禁用 | SSH 用于完整路径中的服务发现，不提供有效登录路径 |
| `labs/bike/healthcheck.js` | 检查 HTTP `/healthz` 与 SSH 握手 | 健康检查覆盖两个服务 |
| `labs/bike/flags/root.txt` / Manifest | 0.1.0 Manifest、镜像种子和原 Challenge 答案一致 | 保留当前 Flag；Bike Challenge 答案必须同步 |
| `.github/workflows/bike.yml` | 原有独立 HTTP 攻击端能通过 SSTI 读取随机 Flag | 本次扩展为两条独立玩家路径和两个干净目标实例 |
| `.github/workflows/bike-release.yml` | 原来 main push 时生成/同步 Flag 并自动提交 | 改为 PR 只读一致性检查；main 不再改写 Flag 或 Challenge |
| `labs/bike/tests/browser_acceptance.py` | Chromium 检查首页、CSS、表单和正常 POST 回显 | 覆盖桌面普通业务 |

### 漏洞原理核查

必须区分两个层面：

1. 应用层把不可信输入拼接进模板源码，造成 SSTI。
2. Handlebars 4.1.1 对原型/构造器访问限制不足，使 SSTI 可进一步触达 JavaScript Function 构造器。

利用链中的 `lookup string.sub "constructor"` 取得 Function 构造器；`with` / `each` 的上下文切换与函数求值行为，再结合 `push` / `pop` / `apply` 组织并调用函数体。直接调用 CommonJS 局部 `require` 会因 Function 构造器不继承词法作用域而失败；当前利用通过 `process.mainModule.require` 访问主模块加载器，再加载 `child_process`。最终命令继承 root Web 进程身份。

当前 CI 已验证 `{{7*7}}` 在重建服务中触发 Handlebars 解析错误。题解明确说明这不是算术表达式求值为 49。

## Challenge 修订

Bike 仅保留一道 Challenge，绑定 `lab: bike`。原拆分没有独立的学习目标，已撤销。

- 分类：Web Security；标签：SSTI；难度：easy。
- 题面直接提供 HTTP 访问地址（80/tcp），不要求网络或端口枚举。
- 删除端口枚举和理论知识 Question，仅保留原有 Flag Quiz。
- 保留独立中文 Writeup，删除重复的 Bike Web 题面与题解。

## Flag 与 CI 验收设计

保留当前 0.1.0 Manifest 和镜像种子 Flag；Flag 生成与一致性校验只关联 Bike 一份题面。撤销拆分引入的额外全端口扫描验收配置，恢复既有单路径验收配置。

单道 Challenge 修订后的验收提交为 `d70b8b97232ae00fd20e0af88b33fc3d95246bea`：[Bike E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48716516173)、[Flag 一致性](https://github.com/10010100111000/AttackBoxModule/actions/runs/48716516414)、[Web Curriculum](https://github.com/10010100111000/AttackBoxModule/actions/runs/48716516372) 和 [镜像构建](https://github.com/10010100111000/AttackBoxModule/actions/runs/48716516410) 均通过。上述证据对应该提交；其后的 Markdown 与记录修订不改变靶机实现，最新提交的 CI 结果需以实际运行记录为准。

## 未解决事项

- `labs/bike/package-lock.json` 不存在，Dockerfile 使用 `npm install`；间接依赖解析未由 lockfile 固定。后续可补锁文件并重新构建验收。
- 页面是 TTP 自行重建的简化样式，不是已证实的 HTB 原始静态资源逐像素复刻。
- 原题 Node.js 精确版本未得到可靠确认；Node.js 20 是 TTP 重建环境版本。

## 本次范围

没有修改 `labs/bike/server.js`、Dockerfile、Node.js/Express/Handlebars 版本、Flag 目标或漏洞机制。修改集中在单道 Bike Challenge、Writeup、Flag 生成/一致性检查和验收配置。没有修改其他 Lab 或 Worker 部署配置。
