# Bike — 既有 Lab 复审记录

## 审查快照

- Lab slug：`bike`
- 审查基线：`main`，`94e0bcd7b6a312bc512871b404b85434a13910dd`
- 首次引入实际 Lab 实现：`7fad2dccbbc773212939d997b41415ccb02d30cc`，2026-11-15 12:57:23 UTC
- 后续目录迁移：`59e0f56fb18c51f59a0ffff35902061d80f977ea`，将原 `challenges/startpoint/bike` 移至 `labs/bike`
- 原制作验收 PR：[#45](https://github.com/10010100111000/AttackBoxModule/pull/45)，已合并
- 本次复审分支：`review/bike`
- 本次审查只涉及 Bike，不修改其他 Lab。

当前 `challenges/bike/` 下只有 `Bike.md`，没有同目录 `writeup.md`；`labs/bike/writeup.md` 是可选的 Lab 级概览，不能替代 Challenge 专项 Writeup。此前不存在 `reports/bike/`，本文件作为该 Lab 的内部审查与验收记录。

## 原题资料与复现边界

已查阅以下公开资料：

1. haunter, *HackTheBox — Starting Point — Tier 1 — Linux — Bike*: https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/
2. Hacking by Doing, *Hack The Box — Bike*: https://hackingbydoing.com/blog/hack-the-box-bike/
3. HTB 官方论坛讨论：https://forum.hackthebox.com/t/starting-point-bike/257565
4. GitHub Advisory Database, GHSA-q42p-pg8m-cqh6: https://github.com/advisories/GHSA-q42p-pg8m-cqh6
5. Handlebars Release Notes: https://github.com/handlebars-lang/handlebars.js/blob/master/release-notes.md
6. Handlebars Security Guide: https://handlebarsjs.com/guide/security.html
7. Node.js CommonJS Modules: https://nodejs.org/api/modules.html
8. MDN Function constructor: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Function/Function

公开资料确认原题的核心路径：Node.js / Express 服务、Handlebars 模板引擎、邮件表单、`{{7*7}}` 触发解析错误、通过构造器链访问 JavaScript 执行能力、使用 Node.js 模块加载器调用 `child_process`，并以 root 身份执行命令。HTB 论坛公开了原始页面 HTML 片段和 HTTP 响应线索。

没有找到可核实的 HTB 原始应用源码或可固定的上游仓库，因此当前 `labs/bike/server.js` 应视为基于公开行为重建的 TTP 实现，而不是原题源码。公开资料没有确认原题 Node.js 精确版本；当前 TTP 使用 Node.js 20、Express 4.18.2、Handlebars 4.1.1。页面样式、健康检查、随机 TTP Flag 和容器启动方式属于 TTP 重建/教学设计。

## 当前实现核查

| 文件/组件 | 当前事实 | 审查结论 |
|---|---|---|
| `labs/bike/Dockerfile` | Node.js 20 Bookworm slim；安装 OpenSSH/tini；暴露 22/80；复制 root Flag；无 USER 指令 | Web 进程以 root 启动，与原题公开的 root 命令执行边界一致；只允许隔离运行 |
| `labs/bike/package.json` | Express 4.18.2、Handlebars 4.1.1 | Handlebars 4.1.1 位于 GHSA-q42p-pg8m-cqh6 受影响范围 |
| `labs/bike/server.js` | `POST /` 接收 `email`；`render(email)` 将输入插入模板字符串后执行 `handlebars.compile(tpl)({})`；异常时返回 `error.stack` | SSTI 源码拼接是直接根因；堆栈回显提供模板引擎指纹，也造成信息泄露 |
| `labs/bike/start.sh` | 启动 sshd 后直接 `exec node /root/Backend/server.js` | Node 进程继承 root 身份；没有独立本地提权阶段 |
| `labs/bike/sshd_config` | 22 端口开放，但密码、公钥、交互式认证均禁用 | 用于保留端口枚举特征，不提供 SSH 登录路径 |
| `labs/bike/healthcheck.js` | 检查 HTTP `/healthz` 与 SSH 握手 | 健康检查覆盖两个服务 |
| `labs/bike/flags/root.txt` / Manifest | 0.1.0 Manifest、镜像种子和 Challenge 答案一致 | Flag 目标不需要更换 |
| `.github/workflows/bike.yml` | 独立 HTTP 攻击端构建目标、检查健康状态、执行 SSTI 并读取随机 Flag | 已有真实玩家可达路径 E2E；本次加强测试断言和攻击端隔离 |
| `.github/workflows/bike-release.yml` | 原来在 main push 时生成/同步 Flag 并自动提交 | 与当前仓库“PR 阶段固定 Flag、main 不修改 Flag/Challenge”的规则冲突；改为 PR 一致性检查 |
| `labs/bike/tests/browser_acceptance.py` | Chromium 检查首页、CSS、表单和正常 POST 回显 | 覆盖桌面普通业务；不声称已验证移动端 |

### 漏洞与版本判断

GHSA-q42p-pg8m-cqh6 将 Handlebars 4.1.1 列入受影响版本范围，修复版本包括 4.1.2。Handlebars 4.1.2 Release Notes 明确说明：通过 `lookup` helper 访问对象 `constructor` 的路径被禁止，以修复 RCE。

Writeup 必须区分两个层次：

1. 应用层把不可信输入拼接进模板源码，造成 SSTI。
2. Handlebars 4.1.1 对原型/构造器访问限制不足，使 SSTI 可进一步触达 JavaScript `Function` 构造器。

还必须解释 Function 构造器创建的函数不继承当前词法作用域，因此 CommonJS 模块局部的 `require` 不可直接访问；当前利用通过 `process.mainModule.require` 取得模块加载器，再调用 `child_process`。不能把 `{{7*7}}` 描述为 Handlebars 成功计算了 49。

## Challenge 审查与修订

本 Lab 只有一道关联 Challenge：`challenges/bike/Bike.md`。

| 项目 | 原状 | 修订 |
|---|---|---|
| category/tags | 缺少必填元数据，解析后会落入“未分类”且无 Tag | `Web Security` / `SSTI` |
| summary | 将站点描述为自行车租赁服务，公开资料不能证明这一业务定位 | 改为建设中站点的邮件通知页面，不添加未经证实的业务 |
| 入口 | 纯 Web 题没有给出 URL/端口 | 明确 `http://<靶机IP>:80/` |
| Quiz | 只有一个泛化 Flag 问题 | 增加模板引擎识别、`require` 作用域错误、命令执行身份三个短 Question，保留同一 Flag |
| Flag | TTP 版本化 Flag | 不更换；Manifest、种子和答案继续保持一致 |
| Challenge Writeup | 缺少 `challenges/bike/writeup.md` | 新增独立中文教学解答，从初始 HTTP 入口讲清完整路径 |
| Lab README | 混有较长内部 E2E 与 CI 实现说明 | 保留运行维护事实，内部验收信息移入本报告 |
| Lab Writeup | 混入 CI 验收边界，技术解释偏短 | 改为简短 Lab 概览，玩家教学细节放在 Challenge Writeup |

三个 Question 的答案均绑定可观察的当前行为：异常堆栈中的 Handlebars、动态函数中未定义的 `require`、以及 `id -un` 得到的 root。对应的验证断言同步加入独立 HTTP 验收脚本。

## Flag 与 CI 证据

- 当前 0.1.0 Manifest、`labs/bike/flags/root.txt` 和 Challenge 的唯一 Flag 答案完全一致；本次不更换 Flag。
- 现有 PR E2E：[#48462561870](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462561870)，`bike-e2e` job 成功，运行提交为 `214d42ba4090c3055fa02bb995c1a312869249c2`。
- 该 E2E 使用真实 Handlebars 4.1.1 目标和独立 HTTP 攻击端；不挂载目标文件系统，不使用 Docker Socket 或 `docker exec`。
- 该次目标镜像大小为 80,757,569 bytes；测试时容器内存约 20.75 MiB、9 PIDs。
- 本次修改不改变目标应用、依赖版本、Dockerfile、服务身份或漏洞机制；测试/工作流变更会触发相应 PR 检查。最终 CI 结果待补充。

## 未解决但不阻塞本次内容复审的事项

- `labs/bike/package-lock.json` 不存在，Dockerfile 使用 `npm install`。直接依赖版本是精确版本，但间接依赖解析未由 lockfile 固定；后续可单独补锁文件并重新验收镜像。
- 当前页面是 TTP 自行重建的简化样式，不是已证实的 HTB 原始静态资源逐像素复刻；现有普通业务行为与公开页面描述相符。
- 当前 Node.js 20 是 TTP 重建环境的版本，不应写成已确认的原题版本。

## 本次范围

没有修改 `labs/bike/server.js`、Dockerfile、Node.js/Express/Handlebars 版本、Flag 目标或利用机制。没有进行 SSH 登录、Linux 提权或其他 Lab 的修改。
