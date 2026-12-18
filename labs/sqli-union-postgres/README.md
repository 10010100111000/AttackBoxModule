# sqli-union-postgres — Northgate Books（UNION 注入 · PostgreSQL 换栈）

自主训练靶机，不是第三方 CVE 复现，也不是 HTB/OffSec 原题复刻。
backlog #13 `sqli-union-alt-stack`：在 Node.js + PostgreSQL 栈上练习
UNION SELECT，重点是 PostgreSQL 严格的类型系统与 JSON API 响应结构，
与仓库已有 PHP + MariaDB/MySQL 的 UNION 题形成对照。

## 业务与数据

Northgate Books 是社区独立书店的线上目录：分类浏览、图书列表/详情、关键词
搜索、会员注册/登录、我的书架、账号中心、关于页、店员后台。
PostgreSQL 种子数据：4 个分类、12 本图书、1 名店员 + 1 名会员、
3 条内部记录、1 条旧系统迁移账号、2 条店内备忘；`sessions`、`shelf`
允许初始为空。Seed 幂等，重启不重复插入。

## 考核机制

图书搜索 `GET /api/search?q=` 把关键词直接拼接进 SQL（旧目录系统遗留
实现），结果集 6 列：`id(int), title(text), author(text),
price(numeric), stock(int), published_year(int)`，以 JSON 返回前端渲染。
PostgreSQL 对 UNION 两侧类型严格匹配：文本放进整数列会报类型错误
（MySQL 的隐式转换在这里不成立），玩家必须用 NULL 占位、把文本数据
放进文本列，必要时 CAST，并通过 `information_schema` 枚举表结构。

三枚 Flag 对应三个真实权限边界：

1. **Web Flag**（`flags/web.txt`）：`internal_records` 内部采购记录中的
   采购令牌，经 UNION 注入读取。
2. **User Flag**（`flags/user.txt`）：经同一注入读到旧系统迁移表
   `staff_migration_accounts` 中的店员临时口令，登录店员后台后在
   `admin_notes` 店内备忘中取得结算复核码。
3. **Root Flag**（`flags/root.txt`，镜像内 `/root/root.txt` 0600）：
   店员备忘中另有构建期生成的 ops SSH 私钥，公钥在 `bookstore`
   用户 `authorized_keys`；非特权 sshd 以 bookstore 身份监听 2222、
   仅公钥认证。sudo 误配置允许 bookstore 免密以 root 执行其可写的
   备份脚本 `/opt/bookstore/scripts/backup.sh`，改写脚本内容即可
   提权读取 Root Flag。

## Flag 结构（工程化）

- 唯一来源：`flags/releases/0.1.0.json` 版本化 Manifest（三枚 Flag，
  键 `web`/`user`/`root`）。
- lab 最外层 `flags/web.txt`、`flags/user.txt`、`flags/root.txt` 与
  Manifest 同步，由 `scripts/generate_sqli_union_postgres_release.py
  --version 0.1.0` 生成/复用（同版本幂等），并同步两个 Challenge
  的全部 Flag Quiz 答案（User Flag 在两题中复用同一值）。
- Dockerfile 用 `COPY` 把 web/user 读入镜像私有路径
  `/opt/bookstore/private/`（0600，seed 读取后写入业务表），root
  读入 `/root/root.txt`（0600 root 属主）。Flag 值不硬编码在源码、
  前端或 seed 代码中。ops SSH 密钥对与 host key 构建期生成，私钥
  seed 写入店员备忘，源码中不存在。
- 格式 `TTP{16 位小写 base32}`，与仓库其他靶机一致。

## Challenge

同一靶机两个 Challenge（`lab: sqli-union-postgres`，各自从干净
靶机独立可走通）：

- `Northgate-Books-UNION-Search.md`（专项）：Web 入口直给，引导题
  考注入点（数据库类型/列数/内部表），Flag Quiz 为 Web Flag 与
  凭据复用取得的 User Flag。
- `challenges/sqli-union-postgres-system/Northgate-Books-System.md`（综合）：只给业务背景与取得最高
  权限的总体目标，不提示端口/服务/路线，无引导题；Flag Quiz 为
  User Flag（中间成果复用）与 Root Flag。

## 运行

```sh
docker build -t ttp-sqli-union-postgres:local -f labs/sqli-union-postgres/Dockerfile labs/sqli-union-postgres
docker run -d --name ttp-sqli-union-postgres -p 127.0.0.1:8080:8080 -p 127.0.0.1:2222:2222 ttp-sqli-union-postgres:local
docker inspect -f '{{.State.Health.Status}}' ttp-sqli-union-postgres
```

单容器、单非特权用户 `bookstore`、普通权限部署（无需
`--privileged`；sudo 的 setuid 二进制在普通 docker run 下可用，
但 `--cap-drop ALL`/`no-new-privileges` 会使其失效，CI 因此不加
这两项）：entrypoint 在数据目录 `initdb`、启动 PostgreSQL（仅
127.0.0.1:5432）、建库、启动非特权 sshd（2222）后启动 Node
应用（8080）。无 root 监督、无多用户隔离、无 Windows、无 Docker
逃逸；root 仅是 sudo 误配置的提权目标。Dockerfile 多阶段构建（deps 阶段 `npm ci` 锁定依赖，
runtime 阶段只带生产依赖）、固定版本（node:22-alpine3.21、
postgresql16、pg 8.13.1 + package-lock）、非 root USER、HEALTHCHECK、
`.dockerignore`。

## 前端来源

| 组件 | 来源 | 版本/许可证 | 复用方式 |
|---|---|---|---|
| Bootswatch Flatly 主题 CSS | https://bootswatch.com/flatly/ | 5.3.3 / MIT | 预编译 CSS vendoring 到 `app/static/assets/bootstrap.min.css`，无 CDN、无外部字体 |
| Bootstrap JS | https://getbootstrap.com/ | 5.3.3 / MIT | `bootstrap.bundle.min.js` 本地化（导航折叠、账号下拉） |
| 页面结构 | Bootstrap 官方 Examples / Start Bootstrap | MIT | 借鉴卡片网格、列表组、居中登录卡片等结构，markup 按书店业务重写 |

许可证文本在 `app/static/assets/LICENSE-*.txt`。

## G1 研究来源

- PortSwigger Web Security Academy, *SQL injection UNION attacks*：
  https://portswigger.net/web-security/sql-injection/union-attacks
  ——借鉴机制：UNION 两要件（列数相同、类型兼容）、NULL 递增探列数、
  逐列探文本列。
- logicbreaker, *SQL injection UNION attack, retrieving multiple values
  in a single column*：
  https://logicbreaker.sh/writeup/sql-injection-union-attack-retrieving-multiple-values-in-a-single-column
  ——借鉴机制：只有部分列能承载文本时的数据排布思路。
- bahadir-sahin, *SQL injection UNION attack: determining the number of
  columns*：https://bahadir-sahin.dev/blog/sql-injection-union-determining-number-of-columns/
  ——借鉴机制：以错误/正常响应变化判定列数。
- PostgreSQL 类型解析（UNION/CASE 类型匹配规则）：
  https://www.typeerror.org/docs/postgresql~9.5/typeconv-union-case
  与 https://chat2db.ai/resources/blog/postgres-union-types-cannot-be-matched
  ——借鉴机制：整数与文本不同类型类别、无隐式转换、需 CAST/NULL 占位。

与原题差异：PortSwigger 实验是单页商品分类过滤、HTML 表格回显；
本台是完整中文书店业务、JSON API + 前端渲染、6 列混合类型结果集，
Flag 在内部采购记录与店员后台备忘中，第二阶段需用注入读到的迁移
凭据真实登录，第三阶段经备忘中的 ops 私钥 SSH 登录并利用 sudo
可写脚本误配置提权。不复制任何 writeup 原文。

## 普通路径验收表（G2）

| 来源页面/控件 | 路由或 API | 预期正常行为 | 实际验证 | 结论 |
|---|---|---|---|---|
| 首页分类/推荐 | `/`、`/api/categories`、`/api/books` | 分类卡片与推荐列表有真实数据 | 本地 HTTP + business_check | PASS |
| 图书列表筛选 | `/books`、`/api/books?category=` | 按分类过滤 | business_check | PASS |
| 图书详情/加书架 | `/book`、`/api/book`、`/api/shelf` | 详情完整、登录后可加书架 | business_check | PASS |
| 关键词搜索 | `/search`、`/api/search?q=` | 命中书名/作者，JSON 返回 | business_check | PASS |
| 注册/登录/退出 | `/register`、`/login`、`/api/*` | 会话建立，错误密码拒绝 | business_check | PASS |
| 账号中心/书架 | `/account`、`/shelf` | 显示用户与书架，匿名跳登录 | business_check + 页面爬取 | PASS |
| 关于页 | `/about`、`/healthz` | 业务说明与实时规模 | 页面爬取 200 | PASS |
| 店员后台 | `/admin`、`/api/admin/overview` | 匿名 401、会员 403、店员可见备忘 | business_check + player_path | PASS |
| 全站内链/静态资源 | 全部页面 | 无 404/500、无 CDN | 本地爬取 | PASS |

## 验证

- `tests/business_check.py`：种子、业务闭环、权限边界、Flag 不泄露。
- `tests/player_path.py`：探列数 → 类型严格性 → information_schema
  枚举 → UNION 读 Web Flag → 读迁移凭据登录店员 → User Flag +
  ops 私钥 → SSH 密钥登录 bookstore → sudo 可写脚本提权 →
  `/root/root.txt`，三枚精确 Flag 与 Manifest 比较。
- 本地以 PostgreSQL 16 + Node 直接跑完整栈验证通过（含重启幂等）；
  镜像构建与隔离容器 E2E 由 `.github/workflows/sqli-union-postgres.yml`
  在 CI 执行。
