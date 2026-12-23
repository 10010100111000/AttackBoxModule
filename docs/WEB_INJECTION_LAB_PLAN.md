# Web Injection Teaching Lab — 页面与利用点规划

> 状态：设计规划，尚未进入靶机实现。
> 开发分支：`feat/web-injection-teaching-lab`
> 项目类型：自主设计的集中式教学 Lab，不是对某一台 HTB / PG / THM 靶机的完整复刻。

## 1. 项目目标与范围

制作一台集中式 Web 教学靶机，以真实业务页面承载 PHP 与 SQL 的基础到高级知识点，并逐步加入适合该技术底座的其他注入场景。

- 一个 Lab、一个 Linux/amd64 Docker 镜像、一个容器；不使用 Docker Compose，不拆分 Web 与数据库容器。
- 当前主技术范围：PHP 7.4 + Apache + MariaDB；SQL 以 MariaDB/MySQL 兼容语义为主。
- Tabler 仅作为轻量公共 UI 组件；页面按业务功能设计，不做大型商城，也不强求所有实验页面长得一样。
- Python、Node.js 暂不进入首轮运行时；后续只有在某个知识点确实需要其原生生态（例如 Jinja2、Express/MongoDB）时，再作为同一容器内的扩展进程评估，不提前引入。
- 不单独设置 BASE 分类。HTTP、Apache、PHP SAPI、请求来源、PDO/MySQLi、数据库权限等底座知识嵌入实际页面和实验观察中。

## 2. 现有复刻规范：哪些继续遵守，哪些不机械套用

本项目不是复刻某台已有靶机，因此不要求还原某一原题的完整服务清单、所有兔子洞、原题攻击链、原题 Flag 数量/位置或原题 UI。PortSwigger 等平台只作为知识点分类和实验梯度参考，不照搬其页面、答案或完整利用步骤。

仍然必须遵守的工程与质量要求：

1. **真实实现**：页面和接口必须真实工作；漏洞来自真实 PHP、SQL、XML、模板或 Shell 执行机制，不使用静态假页面、模拟接口、硬编码输出或测试专用后门。
2. **真实依据**：优先用官方文档、公开源码、CVE/安全公告、真实代码审计和可信研究确认错误模式。自设教学缺陷可以原创，但必须明确标注为教学场景，不冒称 CVE。
3. **业务自然**：搜索、排序、登录、资料修改、报表、XML 导入、邮件预览、网络诊断等页面必须像现实功能；不为塞漏洞制造奇怪输入框。
4. **开源前端优先**：已选 Tabler；复用前检查实际页面、源码与许可证，固定版本/Commit。不要套用 AI SaaS 模板，不做无意义的装饰性 Dashboard。
5. **单容器约束**：多进程/多服务仍放在同一容器；Apache、PHP 和 MariaDB 由容器内进程管理器启动。数据库只监听容器内回环地址，不对外暴露。不得引入 Compose、特权容器、宿主 Docker socket 或宿主敏感目录挂载。
6. **PHP 7.4 固定**：只使用一个 PHP 主版本，不维护 5.x/7.x/8.x 版本矩阵。PHP 7.4 已于 2022-11-28 结束官方支持，选择它是教学兼容性取舍；镜像必须隔离运行，不作为生产服务，也不得直接暴露公网。
7. **Flag 与 Challenge 规范**：Flag 放在真实业务数据/权限边界中，由 Manifest 与 Challenge Quiz 同步；不额外制造通用 `/flag` 接口。题面遵守仓库的中文、入口披露、独立起步、Quiz 答案客观唯一等要求。Writeup 仍然不是默认交付项。
8. **验收**：分别验证容器启动/Healthcheck、普通业务、数据初始化/重置、漏洞真实触发、Flag/Manifest/Quiz 一致性和外部玩家路径。正式 E2E 前执行适配本项目的真实性复盘；复盘重点是“设计依据 → 实际代码/配置 → 可观察验证”，而不是与某台原题逐项比对。

## 3. 单容器技术方案（候选基线）

| 部分 | 选择 | 说明 |
|---|---|---|
| 基础镜像 | 官方 `php:7.4-apache` 系列，固定到可复现的 tag/digest | PHP 7.4 + Apache mod_php，减少额外 Web 运行时 |
| PHP | 7.4.33 | 唯一 PHP 版本；不因某个历史 API 临时引入第二套 PHP |
| 数据库 | MariaDB 10.11 LTS | 单容器内运行；当前计划只考察 MySQL/MariaDB 语义 |
| PHP DB API | PDO + MySQLi | 两种常见接口都可以在实际页面中出现，但每个漏洞必须明确其真实调用方式 |
| 模板 | Twig 3.8.0（仅 SSTI 页面需要） | 该固定版本的 PHP 要求为 >=7.2.5；不直接使用当前要求 PHP 8.1 的 Twig 3 最新版本 |
| XML | DOMDocument / DOMXPath + 固定 libxml | XXE 与 XPath Injection 分开设计；解析器选项必须显式固定 |
| 前端 | Tabler 静态 HTML/CSS/JS | 只复用必要组件，不引入 Vue/React |
| 进程管理 | Supervisor 或同等轻量方案 | 在一个容器内管理 Apache 与 MariaDB；最终选型以镜像构建验证为准 |

MariaDB 10.11 是 LTS 系列，官方社区维护至 2028-02。SQL 相关实验必须注明使用 MariaDB 的实际语法和行为；不将 MariaDB 结果泛化为 MSSQL、PostgreSQL 或 Oracle 的行为。

## 4. 页面与利用点映射

以下是建议的页面和漏洞分配。一个页面可以承载多个关联知识点，但每个利用点都必须对应实际参数、真实后端查询/执行路径和独立验收；不为了数量重复同一种漏洞。

| 页面 / 路由 | 真实业务功能 | 主要利用点 | 难度递进与底座观察 |
|---|---|---|---|
| `/shop/products.php` | 商品列表、搜索、分类筛选、排序、详情 | 字符串/数字型 SQLi、WHERE/LIKE、UNION、ORDER BY 动态标识符 | 从 GET 参数与 PHP 类型处理开始；观察查询上下文、列数/类型、数据库元数据；排序字段不能用普通值占位符绑定，应展示白名单修复 |
| `/account/login.php` | 用户登录与“记住我”会话恢复 | 登录查询逻辑问题；优先考虑 remember-me Cookie 进入 SQL 的真实错误路径 | 覆盖 POST 与 Cookie 两类输入源、Session 创建/恢复、SQL 认证边界；正常密码校验不额外引入不必要的明文密码问题 |
| `/account/profile.php` + `/admin/customers/report.php` | 用户修改资料，管理员生成客户报告 | 二阶 SQL Injection | 第一次保存可使用参数化查询；第二次报告/检索时错误地把已存数据拼入 SQL，体现“存储时安全不代表后续使用安全” |
| `/admin/reports.php` | 销售报表与筛选 | Error-based、Boolean-based Blind、Time-based Blind SQLi | 用不同的真实响应通道区分实验：错误信息、条件响应、时间差；不要在同一请求里伪造三种结果 |
| `/admin/inventory/update.php` | 库存调整、批量更新 | UPDATE/INSERT 上下文、动态字段/排序标识符；必要时再评估 Stacked Queries | 观察 SQL 语句类型、驱动多语句选项和数据库权限；只有驱动确实允许时才标记堆叠查询 |
| `/admin/suppliers/import.php` | 供应商采购订单 XML 导入 | XXE：回显式文件读取、内部请求；Blind/OOB 作为后续扩展 | 真实上传/解析 XML，使用 PHP DOMDocument/libxml；固定解析器版本和选项，不依赖“默认一定有漏洞”的假设 |
| `/admin/notifications/preview.php` | 邮件通知模板预览 | Twig SSTI：表达式识别、模板源码与变量数据的边界、Sandbox 配置 | 真实调用 Twig；对照“固定模板 + 变量”与“用户输入拼成模板源码”的差异 |
| `/directory/search.php` | 员工/供应商 XML 目录搜索 | XPath Injection | 用 DOMXPath 查询 XML 数据；与 XXE 区分：这里考察输入改变 XPath 表达式，而非外部实体加载 |
| `/admin/tools/network-check.php` | Ping / DNS / 网络连通性诊断 | OS Command Injection：直接回显、引号上下文、Blind/Time-based、输出重定向 | PHP 调用真实系统程序；明确 Shell 字符串执行与参数数组执行的区别，进程以 Web 运行用户执行，不以容器 root 执行 |

### 页面取舍说明

- 商品列表/详情承载 SQLi 主线，不再为了每种 SQLi 单独造一个毫无业务关系的表单。
- 二阶 SQLi 必须有“写入 → 存储 → 后续另一请求再次使用”的完整数据流；不能只把输入保存后立即在同一请求触发。
- Blind SQLi 必须让正常响应确实不包含查询结果；Boolean 与 Time-based 要有不同且可测量的观察信号。
- XXE 与 XPath Injection 使用同一 XML 技术底座，但必须是两个不同业务入口和两个不同根因。
- SSTI 必须真实调用 Twig；不能用字符串替换或自己写一个假的模板解释器。
- Command Injection 必须真实调用系统命令；不要将 Argument Injection 混称为 Command Injection。
- OOB SQLi 暂不列入 MariaDB 首轮验收。不同 DBMS 的 OOB 能力差异明显；若将来加入，先选定能真实支持该行为的数据库/组件，再决定是否扩展同一容器。

## 5. PHP 与 SQL 底座知识如何融入页面

不创建独立 BASE 页面或 BASE Challenge；在上面真实功能中观察：

- HTTP Method、Query String、POST Body、Cookie 分别如何进入 PHP。
- PHP 7.4 的字符串/数字转换、数组输入、松散比较与类型处理。
- Apache 如何把请求交给 PHP；PHP 脚本实际以哪个系统用户运行。
- PDO 与 MySQLi 的查询调用差异；预处理语句能绑定值但不能直接绑定表名/列名。
- MariaDB 用户权限、当前数据库、Schema/表/列元数据、事务与错误处理。
- DOMDocument、DOMXPath、libxml 的实际解析行为和配置。
- Twig 的模板编译、渲染与 Sandbox 边界。
- `shell_exec` / `proc_open` 的执行方式、Shell 是否参与解析、子进程权限。

这些知识必须通过页面交互、HTTP 请求/响应、可观察的数据库/进程行为来体现；不新增一个“环境信息”页面让学员直接读答案。

## 6. 当前不纳入首轮的内容

- PHP 5.6、PHP 8.x 多版本矩阵；首轮只用 PHP 7.4。
- Python、Node.js、MongoDB、OpenLDAP、Java/SpEL；保留扩展可能，但首轮不增加运行时。
- MySQL/MariaDB 之外的 DBMS 方言与其专属 OOB 技术。
- ORM Injection：当前采用原生 PHP + PDO/MySQLi，没有真实 ORM 就不虚构 ORM 场景。
- Argument Injection、PHP Eval Injection：保留为后续候选；必须先找到自然业务功能和真实可执行程序/解释器，再决定是否加入。
- 支付、物流、积分、多租户等与注入训练无关的完整商城功能。
- 外部公网 OAST 依赖；需要 OOB 的实验先验证靶机网络与隔离边界，再设计内部/受控回连。

## 7. 制作和验收顺序

1. 先完成页面与数据模型设计，固定商品、用户、订单、供应商 XML、模板、报表等最小业务数据。
2. 先让所有普通页面真实可用，再逐页加入预定的不安全实现；不要先写 Flag 接口再补业务。
3. 每个利用点记录：业务页面/参数 → PHP 入口 → 实际 Sink（SQL / XML Parser / Template Engine / Shell）→ 预期可观察行为 → 安全修复对照。
4. 每个页面的 Flag 放在对应真实业务对象或权限边界中；不强制每页一个 Flag，环境观察点使用 Question，真正跨越边界的目标才用 Flag。
5. 单容器全新启动、Healthcheck、Seed 幂等、重置、普通业务和每个开放利用点的外部玩家验证都通过后，才可认为完成。
6. 不自动扩展到原题不存在的系统提权链；本项目当前目标是 Web 注入教学，不为凑 User/Root 阶段添加 Linux 提权。

## 8. 参考资料与设计依据

以下资料用于理解知识分类和机制；页面文案、业务、源码和利用路径必须独立设计，不复制官方实验题面或完整答案。

- PortSwigger SQL Injection：<https://portswigger.net/web-security/sql-injection>
- PortSwigger SQLi UNION：<https://portswigger.net/web-security/sql-injection/union-attacks>
- PortSwigger Blind SQLi OOB：<https://portswigger.net/web-security/sql-injection/blind>
- PortSwigger OS Command Injection：<https://portswigger.net/web-security/os-command-injection>
- PortSwigger SSTI：<https://portswigger.net/web-security/server-side-template-injection>
- PortSwigger XXE：<https://portswigger.net/web-security/xxe>
- PortSwigger XPath Injection：<https://portswigger.net/kb/issues/00100600_xpath-injection>
- PHP 7.4 官方 EOL：<https://www.php.net/eol.php>
- PHP 官方 Docker Image 文档：<https://github.com/docker-library/docs/blob/master/php/README.md>
- Twig 3.8.0（PHP >=7.2.5）：<https://github.com/twigphp/Twig/tree/v3.8.0>
- MariaDB 10.11 维护周期：<https://mariadb.org/about/>
- Tabler（MIT）：<https://github.com/tabler/tabler>

---

本文件只确定设计方向与页面利用点，不代表 Dockerfile、漏洞代码、Flag、Challenge 或 CI 已实现。任何具体漏洞在编码前仍需固定真实组件/版本、检查源码/配置并验证该行为确实可复现。
