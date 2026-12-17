# DomXss — 栖云帮助中心 DOM XSS 训练靶机

自主训练场景，不是任何第三方产品 CVE 的复现，也不是 HTB/OffSec 原题复刻。
业务与代码均为本仓库自编；漏洞机制来自公开 writeup 中记录的真实
DOM source → sink 模式（见下方来源清单）。

## 业务设计（先业务，后漏洞）

栖云帮助中心是一个中文 SaaS 帮助站点，包含三条真实业务线：

- **知识库**：4 个分类、12 篇已发布帮助文章、1 篇内部草稿；支持分类筛选、
  关键词搜索、文章详情与阅读计数。搜索词通过 URL hash（`#q=关键词`）传递，
  便于分享链接且不进入服务器日志；最近搜索保存在浏览器 localStorage。
- **工单支持**：注册用户提交工单、回复、标记解决；客服/管理员可查看全部
  工单并回复，内部备注对客户不可见；工单有分类、优先级与状态流转。
- **内容审阅**：登录用户把本站链接提交给管理员审阅，管理员 Bot 用真实
  headless Chromium 以管理员身份打开链接核对，完成后更新审阅状态。
- **分享卡片**：合作站点把帮助卡片嵌入自己页面，通过 `postMessage`
  把文章标题与摘要传给嵌入框渲染。

角色与权限：匿名可浏览公开文章与搜索；注册客户管理自己的工单与审阅请求；
客服可处理全部工单；管理员另可查看管理后台与内部备忘。管理员密码为每实例
随机生成、仅通过组权限受限文件共享给本地审阅 Bot，源码中不存在已知管理员
或客服口令。

数据模型：`users / categories / articles / tickets / ticket_messages /
review_requests / internal_notes / sessions`（SQLite，外键约束）。
Seed 预置 7 个用户（管理员、2 名客服、4 名客户）、4 个分类、13 篇文章
（12 已发布 + 1 草稿）、6 张带消息的工单（不同状态）、3 条管理员内部备忘、
2 条已完成审阅请求。允许为空的表：`sessions`（登录时创建）。
Seed 幂等：重复启动不重复插入，Flag 备忘按版本化 Manifest 值更新。

## 漏洞机制与公开 writeup 来源（G1）

三条真实 DOM source → sink 路径，均为 `innerHTML` sink：

| 路径 | Source | Sink | 公开机制来源 |
|---|---|---|---|
| 搜索页标题渲染（含 `hashchange` 重渲染） | `location.hash` 的 `q` 参数，经 `URLSearchParams` 解码 | `heading.innerHTML` | DomGoat Level 1（hash → innerHTML）；PortSwigger jQuery selector + hashchange lab 的 hashchange 触发方式 |
| 最近搜索渲染 | `localStorage` 中的 `qiyun_recent_searches` | chip 元素 `innerHTML` | DomGoat Level 6（localStorage → innerHTML） |
| 嵌入卡片渲染 | 跨源 `postMessage` 的 `event.data`，不校验 `event.origin` | 卡片标题/摘要 `innerHTML` | PortSwigger「DOM XSS using web messages」lab 及多篇公开 writeup（iframe + `postMessage(payload,'*')`） |

参考资料（仅借鉴机制，未复制文字或原题内容）：

- PortSwigger Web Security Academy, *Controlling the web message source*：
  https://portswigger.net/web-security/dom-based/controlling-the-web-message-source
- PortSwigger Web Security Academy, *Lab: DOM XSS using web messages*：
  https://portswigger.net/web-security/dom-based/controlling-the-web-message-source/lab-dom-xss-using-web-messages
- logicbreaker, *DOM XSS using web messages*：
  https://logicbreaker.sh/writeup/dom-xss-using-web-messages
- siunam, *DOM XSS using web messages*（PortSwigger lab writeup）：
  https://siunam321.github.io/ctf/portswigger-labs/DOM-Based-Vulnerabilities/dom-1/
- GaDaK-H1, *DOM Based Vulnerabilities*（含 web messages / JavaScript URL /
  JSON.parse / hashchange 等 lab 笔记）：
  https://gadak-h1.github.io/posts/dom-based-vuln/
- 0daylabs (teambi0s), *From 4 sources to 3 sinks in DOM XSS — DomGoat
  level 1-10 writeup*（hash、postMessage、localStorage 等 source 分类）：
  https://blog.0daylabs.com/2019/02/24/learning-DomXSS-with-DomGoat/
- HTB Headless 公开 writeup（管理员 Bot 审阅用户提交内容、XSS 在管理员
  会话中执行的业务形态参考；本题为 DOM 型而非存储型）：
  https://asbawy.com/writeups/htb-headless

与原题的差异：PortSwigger lab 是单页 `print()` 证明，本靶机把三类 source
放进完整帮助中心业务，Flag 位于管理员内部备忘（受保护 API），需经内容审阅
流程在管理员浏览器中执行 DOM XSS 后以管理员身份读取并回传。会话 Cookie 为
`HttpOnly; SameSite=Lax`，因此跨源 iframe 中的 postMessage 路径可证明目标源
内代码执行，但不能直接携带管理员会话读取内部备忘；取旗路径为同站搜索链接
经审阅流程打开。这一点在 Challenge writeup 中如实说明。

## Flag 机制

- 格式 `TTP{16 位小写 base32}`，版本化 Manifest 为唯一值来源：
  `flags/releases/<version>.json`，由 `scripts/generate_dom_xss_release.py`
  生成/复用，并同步 `flags/user.txt` 与 Challenge 的 Flag Quiz 答案。
- 镜像构建时 Flag 文件烘焙到 `/opt/dom-xss/private/flag.txt`（0600，
  仅应用用户可读，不在 Web 根目录）；应用正式 Seed 在每次启动时把它写入
  管理员专属内部备忘「应急访问令牌轮换记录」，仅 `GET /api/admin/internal-notes`
  （管理员会话）可读。公开页面、静态资源、匿名与客户响应均不含 Flag。
- 入口脚本不生成、不轮换 Flag；同版本重建与重启值不变。

## 运行

```sh
docker build -t ttp-dom-xss:local -f labs/dom-xss/Dockerfile labs/dom-xss
docker run -d --name ttp-dom-xss -p 127.0.0.1:8080:8080 ttp-dom-xss:local
docker inspect -f '{{.State.Health.Status}}' ttp-dom-xss
```

组件：Python 3.12 标准库（http.server + SQLite，无应用依赖）、
Chromium headless shell + pyppeteer 2.0.0（管理员审阅 Bot）、Alpine 3.23。
监听 8080。应用与 Bot 都以同一个非特权用户 `domapp` 运行，审阅队列与
管理员口令文件位于 `/run/dom-xss/`。

**管理员自动化（同镜像、随容器启动、无人点击）**：Bot 不是外部服务，
而是打进同一个 Docker 镜像（`bot/review.py` + Chromium + pyppeteer），
由入口脚本 `scripts/start.sh` 在 Web 应用健康后自动启动。Bot 启动时先用真实 Chromium 走登录页完成一次管理员登录自检，
通过后才写 `bot.ready`；容器 HEALTHCHECK 同时要求 `/healthz` 正常且
`bot.ready` 存在（入口脚本启动 Bot 前会删除旧标记），因此容器显示 healthy 即代表
管理员自动化已就绪。玩家只需通过 HTTP 提交审阅链接，Bot 自动从队列
领取、登录管理员账号、打开链接、等待页面脚本执行，并通过管理员 API
把审阅标记为已完成；失败时最多自动重试 3 次。全过程不需要任何人
手动点击，攻击端也不代替管理员操作。

## 前端来源与页面清单

前端基于开源 Bootstrap 模板体系重做（借鉴结构与组件，未整站复制任何
带品牌内容；业务文案与数据均为本站自编）：

| 组件/层 | 上游项目或 URL | 版本 | 许可证 | 实际复用内容 |
|---|---|---|---|---|
| CSS 框架/主题 | Bootswatch Flatly — https://bootswatch.com/flatly/ （源码 https://github.com/thomaspark/bootswatch） | 5.3.3 | MIT | 预编译主题 CSS，vendored 为 `app/static/assets/bootstrap.min.css`；移除了 Google Fonts `@import` 以便离线部署，改用系统字体栈 |
| JS 组件 | Bootstrap — https://getbootstrap.com/ （源码 https://github.com/twbs/bootstrap） | 5.3.3 | MIT | `bootstrap.bundle.min.js`（导航折叠、账号下拉菜单），vendored 于 `app/static/assets/` |
| 页面结构参考 | Bootstrap 官方 Examples（Dashboard / Sign-in / Album）https://getbootstrap.com/docs/5.3/examples/ ；Start Bootstrap 免费模板（SB Admin 等）https://startbootstrap.com/ | — | MIT | 借鉴后台侧栏+概览卡片+表格、居中登录卡片、卡片网格等布局结构，markup 按本站业务重写 |

许可证文本随资源保存在 `app/static/assets/LICENSE-bootstrap.txt` 与
`LICENSE-bootswatch.txt`；min 文件保留上游版权头。部署不依赖任何 CDN，
全部静态资源随镜像本地提供。站点级覆盖样式在 `assets/style.css`（少量）。

页面清单（统一 Bootstrap 导航含登录态下拉、页脚）：首页（hero 搜索+
分类卡片+热门文章）、帮助文章（分类/关键词筛选）、文章详情（相关文章
侧栏）、搜索、我的工单、工单详情（信息侧栏）、内容审阅、分享卡片、
嵌入卡片、登录、注册、管理员后台（侧栏+概览卡片+表格）、账号中心
（当前用户、工单/审阅统计与最近记录）、关于栖云、服务状态（实时读取
`/healthz`）。所有页面数据来自现有 API，表单真实提交。

## 普通路径验收表（G2）

| 来源页面/控件 | 路由或 API | 预期正常行为 | 验证方式 |
|---|---|---|---|
| 首页分类卡片 | `/articles?category=` | 按分类列出文章 | business_check + 浏览器走查 |
| 首页/搜索页搜索 | `/search#q=`、`/api/articles?q=` | 关键词命中已发布文章 | business_check 搜索「发票」 |
| 文章详情 | `/article?slug=` | 展示正文并计阅读量；草稿 404 | business_check |
| 注册/登录/退出 | `/api/register`、`/api/login`、`/api/logout` | 会话建立与注销，错误口令 401 | browser_proof / business_check |
| 我的工单 | `/api/tickets` 及消息/状态接口 | 创建、回复、解决；客户只见自己的工单 | business_check |
| 内容审阅 | `/api/review-requests` | 提交本站链接，Bot 审阅后状态变已审阅 | browser_proof |
| 分享卡片 | `/share-card`、`/embed/card.html` | 选文章后卡片预览更新 | dom_paths（真实浏览器） |
| 管理后台 | `/admin`、`/api/admin/*` | 管理员见统计/备忘/工单；客户 403、匿名 401 | business_check |
| 账号中心 | `/account`、`/api/me`、`/api/tickets`、`/api/review-requests` | 登录用户见自己的资料、统计与最近记录；匿名跳转登录 | 本地 curl 爬取 + 登录态走查 |
| 关于/服务状态 | `/about`、`/status`、`/healthz` | 关于页显示真实知识库规模；状态页实时反映健康检查 | 本地 curl 爬取 |
| 全站导航/页脚链接 | 各页面内链 | 点击均进入有效页面，无 404/500 | 本地 curl 爬取全部内链 |

## 验证与边界

CI（`.github/workflows/dom-xss.yml`）在隔离内部网络中运行一个目标实例与
独立非特权攻击端，依次执行：Manifest/烘焙文件/Challenge 答案一致性、
工程与正常业务检查（`tests/business_check.py`）、三条 DOM 路径真实浏览器
执行（`tests/dom_paths.py`，攻击端自己的 Chromium）、玩家路径取旗
（`tests/browser_proof.py`：注册 → 提交审阅链接 → 管理员 Chromium 执行
DOM XSS → 读取内部备忘 → 回调精确 Flag）、容器重启后 Seed 幂等复查。
日志不打印完整 Flag。Worker 部署与生产网络不在本 Lab 验收范围。
