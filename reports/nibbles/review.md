# Nibbles — 内部复审与修订记录

复审日期：2026-12-12  
复审基线：main，提交 `93c9bf19a53e26a53d6d77284ca45c64f02ab604`  
复审分支：`review/nibbles`

## 1. 原题与公开资料

本 Lab 对应退役的 Hack The Box Nibbles。当前重建保留 Nibbleblog 4.0.3 的真实上游程序、My Image 插件上传处理器和实际 sudo 权限边界，不声称当前容器是原始 HTB 镜像。

主要参考：

- Nibbleblog 上游提交：`https://github.com/dignajar/nibbleblog/tree/6fe138276e82ed604bb35a960327a4ac0b485097`。
- Nibbleblog 上传处理器：`https://github.com/dignajar/nibbleblog/blob/6fe138276e82ed604bb35a960327a4ac0b485097/admin/controllers/plugins/config.bit`。
- My Image 插件：`https://github.com/dignajar/nibbleblog/blob/6fe138276e82ed604bb35a960327a4ac0b485097/plugins/my_image/plugin.bit`。
- CVE-2015-6967：`https://nvd.nist.gov/vuln/detail/CVE-2015-6967`。
- 0xdf，*HTB: Nibbles*：`https://0xdf.gitlab.io/2018/06/30/htb-nibbles.html`。
- cornfield，*HTB: Nibbles*：`https://cornfield.sh/htb-nibbles/`。
- Haft，*Nibbles*：`https://haft.ovh/Offensive-Security/HTB/Machine-Write-ups/nibbles`。

公开资料一致确认原题的主要路径：发现 Nibbleblog，取得 admin 登录，利用 My Image 上传 PHP 文件，以 nibbler 身份执行命令，再利用 sudo 允许执行的 monitor.sh 获取 root。admin:nibbles 是上下文猜测得到的弱口令，不是从 users.xml 中直接泄露的密码。公开 users.xml 可确认 admin 用户并显示登录失败/黑名单相关记录；公开 config.xml 中的站点名称和通知邮箱提供了猜测线索。

## 2. 当前实现审计

### Nibbleblog 与 CMS 初始化

- Dockerfile 固定上游提交 `6fe138276e82ed604bb35a960327a4ac0b485097`，构建时核对版本常量 `4.0.3` 和上传处理器中的 `move_uploaded_file`。
- 容器使用 Alpine 3.15、PHP 7.4、Apache；这与原题 Ubuntu 环境不同，README 已明确标注。
- `scripts/bootstrap.php` 调用上游安装程序生成 XML 数据，不替换 CMS 登录、插件管理或上传逻辑。
- Bootstrap 将站点名称设为 `Nibbles`、通知邮箱设为 `nibbles@nibbles.local`，创建管理员账户 `admin`，并使用原题弱口令 `nibbles`。密码不是从公开 XML 文件直接读出；Writeup 必须把它描述为上下文猜测，而不是凭据泄露。
- 首页 `labs/nibbles/site/index.html` 是最小化的 Hello world 行为重建，并通过 HTML 注释暴露 CMS 子目录。原题私有首页未公开，不能声称逐像素复刻。

### CVE-2015-6967 上传路径

上游 `admin/controllers/plugins/config.bit`：

1. 从上传文件名取得扩展名。
2. 使用表单字段名与扩展名构造目标文件名。
3. 调用 `move_uploaded_file()` 保存文件。
4. 只有当 POST 中存在对应的 `image_resize` 字段时，才进入图片缩放处理。

上游 `plugins/my_image/plugin.bit` 定义文件字段 `image`。因此，上传名为 `proof.php` 的文件会保存为插件目录中的 `image.php`。当前 E2E 使用真实 CMS 登录、插件配置路由和真实上传处理器，未添加模拟 API。

当前 Dockerfile 将 Apache User/Group 配置为 `nibbler`，所以 PHP 文件执行命令时返回 UID 1001。该身份不是 CMS 管理员 `admin`，也不是宿主机 root。

### sudo 维护脚本

- Dockerfile 创建真实 sudoers 规则：`nibbler ALL=(root) NOPASSWD: /home/nibbler/personal/stuff/monitor.sh`。
- 原题的 `personal.zip` 未公开；当前镜像按公开攻击链重建普通维护脚本归档。
- 归档中的脚本由 `nibbler` 所有，权限为 `0755`。因此文件所有者 `nibbler` 可以修改脚本内容，但其他普通用户不能写入。
- sudo 允许以 root 执行该固定路径。低权限用户可修改脚本内容，再通过 sudo 让 root 执行修改后的内容。
- 这是实际 sudo 和文件系统权限边界，不是 SUID 模拟程序或容器逃逸。

### 原题与重建差异

| 项目 | 原题公开环境 | 当前重建 |
|---|---|---|
| 操作系统 | Ubuntu 环境 | Alpine 3.15 |
| PHP | 原题旧版 PHP | PHP 7.4 |
| Nibbleblog | 4.0.3 | 原版 4.0.3 上游提交 |
| 首页 | 简单欢迎页 | 有明确标注的行为重建 |
| personal.zip | 原题私有内容 | 按公开结构重建的维护脚本归档 |
| monitor.sh 权限 | 公开资料通常记录 world-writable | nibbler 所有、owner-writable（0755） |
| sudo 路径 | monitor.sh 的固定绝对路径 | 保留相同 sudo 路径与执行身份 |

重建保留了攻击所需的权限边界，但不伪称所有文件权限、操作系统和私有数据都与原题逐字一致。

## 3. 三道 Challenge 的审查决定

保留三个既有 Challenge，不新增 Flag：

| Challenge | Category | Tags | 目标 |
|---|---|---|---|
| Nibbles | Linux Privilege Escalation | File Upload、Sudo | 从初始状态完成完整攻击链，提交 User 与 Root Flag |
| My Image | Web Security | File Upload | 从初始状态完成 CMS 发现和上传利用，提交 User Flag |
| System Monitor | Linux Privilege Escalation | File Upload、Sudo | 从初始状态重新完成 Web 初始访问，再利用维护脚本权限取得 Root Flag |

三个 Challenge 绑定同一 Lab 镜像，但各自从全新实例开始。My Image 和 System Monitor 不依赖其他 Challenge 的账户、Shell、上传文件、Session 或已完成状态。System Monitor 的 Root Flag 与综合 Challenge 的 Root Flag 相同，这是同一真实目标的复用，不是额外制造 Flag；此关系只在内部记录。

### 玩家正文边界

- 不在 Challenge 正文预先给出端口、隐藏目录、主机名、凭据或完整利用顺序；这些属于初始调查的一部分。
- My Image 的正文描述博客媒体管理业务和目标，不直接公布 CVE、上传路由或文件保存路径。
- System Monitor 从公开服务开始，不再要求玩家先完成另一道题，也不在正文声称已经取得 nibbler Shell。
- 玩家可见 Writeup 分别针对各自目标，从全新实例讲清完整路径；不提及兄弟 Challenge、共享 Flag 或平台内部设计。

## 4. Guided Mode Question 证据

所有 Question 的答案都属于玩家可见的精确事实或公开 CVE 标识，不要求猜测开发者意图，不使用“字符串拼接”“权限过高”等描述性中文答案。

| 考点 | 标准答案 | 玩家可见证据 |
|---|---|---|
| 首页注释中的应用目录 | `/nibbleblog/` | 根页面原始 HTML 注释 |
| CMS 版本 | `4.0.3` | `/nibbleblog/README` |
| 管理员用户名 | `admin` | `content/private/users.xml` |
| 漏洞公告 | `CVE-2015-6967` | NVD / GitHub Advisory 等公开记录 |
| 图片管理插件 | `My Image` | 登录后的 Plugins 页面 |
| PHP 命令执行用户 | `nibbler` | 上传文件执行 `id -un` / `id -u` 的实际响应 |
| 维护归档 | `personal.zip` | nibbler home 目录的文件列表 |
| sudo 授权脚本 | `/home/nibbler/personal/stuff/monitor.sh` | `sudo -l` 输出 |

不把 `admin:nibbles` 作为 Question 答案，因为它来自上下文猜测，不是唯一可侦察的事实。它只在 Writeup 中解释原题的弱口令线索。

每道 Question 都有独立 Hint，Hint 只指向需要观察的页面、请求、文件或命令结果，不直接给出答案或完整利用命令。

## 5. Flag 与生成器

保留当前 `0.1.0` Manifest，不轮换 User/Root Flag。现有：

- `labs/nibbles/flags/user.txt`
- `labs/nibbles/flags/root.txt`
- `labs/nibbles/flags/releases/0.1.0.json`
- 综合 Challenge 两个 Flag Quiz
- My Image 的 User Flag Quiz
- System Monitor 的 Root Flag Quiz

必须逐项保持一致。

原生成器按文件中全部 `answer:` 行同步 Flag。加入 Question 后，这会覆盖过程题答案。本次改为解析顶层 Quiz 区块，只更新 `kind: flag` 中的答案；`kind: question` 的答案不被修改。生成器在写入前还检查每个 Quiz 的 kind、prompt、answer、match，以及 Question 是否具有 Hint。

## 6. E2E 工作流

旧 `.github/workflows/nibbles-e2e.yml` 仅支持手动触发，使用 `contents: write`，在工作流中生成/复用 Flag，并能在 main 上自动提交发布产物。这不符合当前仓库的 Flag 生命周期约定。

修订后：

- PR 变更相关 Lab、Challenge、生成器或工作流时触发；保留 workflow_dispatch 供人工复跑。
- 只使用 `contents: read`。
- 只读取已经提交的 Manifest、Flag 文件和 Challenge 答案；不在 CI 生成或轮换 Flag。
- 重新运行同版本生成器，验证幂等性和 Question 答案不被覆盖。
- 构建真实目标与独立非特权攻击端，在内部 Docker 网络中从新实例完成 CMS 上传、User Flag、sudo monitor、Root Flag 全链路。
- 不提交文件、不推送分支。新版本 Flag 必须在 PR 准备阶段由维护者运行生成器并提交产物；main 镜像工作流只构建和发布。

## 7. 验收状态

本次没有修改 Dockerfile、应用源码、服务配置、运行依赖、权限设置、Flag 初始化或漏洞利用机制。按既有复审规则，文档/Quiz/生成器/工作流调整不改变靶机核心实现；仍由新 PR 工作流执行完整链路，以验证工作流和生成器的当前实现。

- 旧完整链路证据：`https://github.com/10010100111000/AttackBoxModule/actions/runs/46172765294`，对应旧提交，不作为本次修订后的验收结果。
- [Nibbles read-only full-chain E2E #28](https://github.com/10010100111000/AttackBoxModule/actions/runs/48882541998)：**通过**。静态 Quiz/Hint 检查、Flag/Manifest/答案一致性、生成器同版本幂等性、目标与攻击端构建、健康检查，以及从全新实例完成 CMS 上传 → User Flag → sudo monitor → Root Flag 的真实链路均通过。该运行测试的提交为 `c81a6d4990f09dc7f9199c30dcc6cc0fe572e0aa`。
- [Build and publish lab images #2225](https://github.com/10010100111000/AttackBoxModule/actions/runs/48882542078)：**构建与启动健康检查通过**；PR 阶段未执行发布步骤。
- `catalog/web-curriculum.json` 已更新 Nibbles 最新 E2E 证据与测试提交；人工浏览器验收状态仍保留 `not_reviewed`。
- 桌面浏览器的人工后台功能复查：本次未执行。现有健康检查覆盖首页、博客、分类、主题 CSS、jQuery、Atom、Sitemap 和后台登录页；发布、评论、设置等已认证后台变更功能仍未在本轮逐项人工验收。
- Catalog 的 `manual_validation.status` 仍为 `not_reviewed`，本次不把 CI E2E 误标为人工浏览器验收。

## 8. 本次文件范围

只修改 Nibbles 相关文件：

- 三份 Challenge 正文：元数据、业务描述和 Guided Mode Question/Hint。
- 三份独立 Challenge Writeup。
- Nibbles Flag 生成器：只更新 Flag Quiz 答案。
- Nibbles E2E 工作流：PR 触发、只读权限、Manifest/Quiz 校验和独立攻击端完整链。
- Lab README：服务端口、Challenge 范围和自动验收说明。
- `catalog/web-curriculum.json`：更新最新完整链路 CI 证据与提交 SHA，人工浏览器验收状态不变。
- `docs/LAB_SKILL_COVERAGE.md`：刷新生成报告的 Snapshot 日期；技能映射内容没有变化。
- 本报告：原题对照、实现边界、Challenge 决策和验证记录。

没有修改其他 Lab、全局规范、靶机核心代码或现有 Flag 值。
