# Funnel 复审记录

## 范围

Funnel 0.1.0；保留一台 Lab、一道 Challenge 和一枚既有 Flag。前两轮仅进行静态及工程检查；第三轮按用户确认调整诊断与维护客户端权限。不轮换 Manifest，不增加提权阶段。

## 已核对的证据

- 真实组件：vsftpd、OpenSSH、PostgreSQL 15。Dockerfile 仍安装 PostgreSQL 客户端。
- 历史 GitHub Actions [运行记录 #46305308041](https://github.com/10010100111000/AttackBoxModule/actions/runs/46305308041) 的结论为 success，对应提交 `2948369efc144b8ae53275a1f6e64c50b22ad6f6`。
- 静态检查旧验收脚本发现预置账户和密码，且未使用 Hydra。因此不能用历史成功记录证明已经从文档独立发现有效身份，也不能证明密码策略考点的覆盖。
- PostgreSQL 客户端仍存在于目标镜像。仅监听回环地址不等于本机访问受到排他限制；实际认证和授权行为需要独立核验。尚未验证本机客户端的运行结果，不将其描述为已经确认的绕过。
- 原有发布工作流授予 contents: write 并执行推送；PR 工作流原本生成临时版本，不能证明提交中固定发布数据的一致性。

## 本次工程修订

- 补齐 Challenge 主分类、服务 Tag 和两个非凭据类客观 Question。
- 发布脚本识别顶层 Quiz 的 kind，只更新唯一 Flag Quiz 的 answer，并提供只读 --check。
- 新增合成数据回归测试；PR 一致性 CI 使用已提交的 0.1.0 Manifest，不生成临时 Flag，不推送提交。
- 删除旧自动发布 Flag 的工作流。既有网络 E2E 保留手动入口，未扩展测试脚本，也不再由此类 PR 自动触发。
- README 仅记录部署、健康和发布维护事实。

## 验收状态与边界

本次属于静态工程与内容修订。历史网络 E2E 证据仍保留为历史记录，不代表本次提交已经完成真实玩家路径验收。未改变靶机服务、权限或认证配置；未新增自动化口令尝试、目标访问链或完整操作型 Challenge Writeup。原先的账户发现与访问路径排他性问题仍未验收。人工验收状态保持 not_reviewed，不应将本次修订标记为完整复审完成。

实际部署必须保持隔离，禁止公开暴露训练实例；正常生产系统应采用独立凭据、禁用不必要的匿名访问、最小权限和严格数据库认证。

## 第二次修订

- 增加隔离 Docker 网络的工程边界检查：容器启动与健康、数据库回环可用性、独立诊断容器对 SSH TCP 监听的正向连通性控制，以及数据库对外部容器地址拒绝连接的负向检查。
- 管理侧仅查询监听配置和认证规则类型/语法，不查询业务数据或 Flag，不进行口令尝试。该诊断不证明普通本地账户被拒绝，亦不证明 SSH 转发是唯一访问路径。
- 元数据测试增加旧式反引号围栏、错误 Lab 绑定、未闭合围栏和非法 Manifest 的回归用例。
- CI 增加仅针对 review/funnel 的 push 触发，便于在创建 PR 前执行只读检查。工作流使用只读仓库权限且不保留 checkout 凭据。
- 新增中文协议与权限边界说明；不是完整操作型 Writeup，尚不能认定玩家教学交付完成。

新增运行检查以对应提交的 CI 结果为准；提交源文件不等于已运行通过。对于共享网络命名空间的普通 SSH Shell，限制特定客户端程序本身无法建立可靠的访问权限边界。需另行评估权限隔离与教学目标是否一致，而非直接承诺隧道排他性。

## 第三次修订：明确教学目标

用户确认 SSH Local Port Forwarding 是推荐教学路径，而非唯一合法解法。撤销“必须排除所有其他访问方式”的验收要求，不为此额外修改数据库认证、角色或 SSH 转发规则。

- 上一轮工程 CI [#48899118254](https://github.com/10010100111000/AttackBoxModule/actions/runs/48899118254) 的 consistency 与 service-boundary 两个 Job 均已通过，对应提交 `c8d49c492486112b269fc4b5e52ca7275238754a`。
- 增加 iproute2；保留数据库包及维护所需工具，仅限制交互和数据维护客户端的实际可执行文件为 root:postgres 0750。使用包管理器的 statoverride 而不是伪造命令、替换协议或仅改变 PATH。
- 新增普通诊断身份不可执行维护客户端、数据库维护身份仍可执行、普通诊断身份可使用 ss 的工程检查；同时验证 FTP 欢迎文本与新增 Question 一致。
- 补充真实服务欢迎信息及 SSH 标准术语 Question；不公布凭据或具体数据访问命令。
- 现有 Manifest、Flag 值及服务认证策略不改。新运行行为以本轮提交的 CI 结果为准，不能直接复用上一轮成功记录。
- 账户发现与完整玩家 E2E 仍未重新验证；中文说明不等同于完整操作型 Writeup。人工验收继续保持 not_reviewed。

## 第四次修订：验证实际普通账户

- 已确认 [工程 CI #48902217406](https://github.com/10010100111000/AttackBoxModule/actions/runs/48902217406)（提交 `fc43a3e4b1b0eb197f6a3326f5786ead1d9a29fd`）的 consistency 和 service-boundary 两个 Job 均成功。实际构建、启动、网络监听、普通诊断身份的维护客户端执行限制、维护身份的客户端可用性、ss 诊断、FTP 欢迎信息及只读发布一致性均有已运行证据。
- 本轮扩展工程测试，对镜像中所有普通交互式 Shell 账户逐一检查维护客户端执行权限与 ss 的可用性。要求至少存在一个符合条件的账户，防止空集合导致虚假通过。该检查只在容器管理侧切换本地测试身份，不尝试认证，不查询业务数据。
- 不再修改 Dockerfile、服务认证、Flag 或网络行为；本轮新增账户权限检查须由对应提交的 CI 验证。
- 历史玩家 E2E 证据仍明确对应旧提交；尚未重新验证完整玩家路径，不将本轮工程测试作为其替代。隧道排他性不是验收要求，人工状态仍为 not_reviewed。

## 第五次修订：对照 main 的既有 Lab 复审规范

- `a3ef75377a10a2046b4ef4cc6a4cb6f9df4b83f3` 对应的 [工程 CI #48903846437](https://github.com/10010100111000/AttackBoxModule/actions/runs/48903846437) 已完成，consistency 和 service-boundary 两个 Job 均为 success；这是工程证据，不是玩家路径 E2E。
- 分类 Linux Fundamentals、难度 easy、显示名称 Funnel 和 lab 绑定保持不变。Tag 保留规范表列出的 FTP、SSH；PostgreSQL 仍是实际学习内容，但不将未列入非 Web 规范词表的服务名新增为筛选标签。
- 保留原有四道 Question 和既有 Flag；加入 PDF 文件名检查点，按现有 FTP 目录内容及构建文件核对。Welcome banner 对应 vsftpd 配置，数据库类型与监听地址对应 PostgreSQL 初始化和工程 CI，转发模式依据 OpenSSH 手册。题面去掉不必要的 Web 页面说明；Hint 不公布凭据、命令序列或 Flag。
- 重写中文专项 Writeup，按侦察、FTP 资料、SSH 身份、监听范围、本地转发和数据库认证/授权组织，解释正常机制与本题配置差异。未把 Flag 值写入题解。具体账号发现的逐次认证记录和最终 SQL 查询实测输出仍待补充，不将源码中的信息描述为本次玩家实测。
- 保持现有 0.1.0 Flag、种子、Manifest、核心服务和数据库权限不变。
- 仅为本 review 分支启用既有隔离网络 E2E 的 push 触发，保留手动入口和只读仓库权限。既有 E2E 使用预选训练账户，能够检查已知身份的完整连接链，但不能证明从候选名单独立发现有效身份或覆盖 Password Spraying。以新运行实际结论为准，不将提交当作运行通过。
- 当前人工验收仍为 not_reviewed；完整玩家路径中账户发现与完整教学操作证据尚未闭环。没有新增隧道排他性要求。

## 第六次修订：核对现有网络验收与补充教学检查

- 提交 `7341c3f829bf8a9d8ec580b8ab90ad9b13d0fd73` 的 [工程 CI #48905459029](https://github.com/10010100111000/AttackBoxModule/actions/runs/48905459029) 与 [网络 E2E #48905459064](https://github.com/10010100111000/AttackBoxModule/actions/runs/48905459064) 均为 success。已读取 Job 日志：匿名 FTP、邮件/PDF、已知训练身份 SSH 登录、本地转发、真实 PostgreSQL 查询、提交 Manifest 与实际 Flag 精确比较均通过。
- 本轮使验收脚本真实解析邮件 To 字段的五个训练账户和 PDF 策略，不再在验收脚本中硬编码默认密码；对预期训练身份增加错误凭据的负向控制、真实登录身份、普通用户监听状态、直接连接拒绝、PostgreSQL 版本及数据表检查。固定测试目标容器别名，并确认 CI Docker 网络为 internal；测试容器以非 root、移除 capabilities、禁止提权的方式运行。
- 预期身份仍作为固定 fixture 的正向断言使用。因此，本轮不是独立选择有效身份的验收，不将其描述为 Password Spraying 实测通过。
- 增加登录身份的客观 Question；Writeup 补齐 FTP 下载和身份核对步骤、数据库元命令与机制解释。Flag、版本 Manifest、运行服务和权限均未修改。
- catalog 的历史网络证据更新为已实际成功的 7341c3f，人工状态保持 not_reviewed。本轮新增断言以本提交触发的 CI 结果为准。


## 第七次修订：教学题解与公开资料对照

- 已核对提交 `9b4e0fb13be468807eb9197e11a505928206e2a8` 的[工程检查 #48907548440](https://github.com/10010100111000/AttackBoxModule/actions/runs/48907548440) 和[网络验收 #48907548426](https://github.com/10010100111000/AttackBoxModule/actions/runs/48907548426)，均为 success。网络日志确认真实文件读取、邮件与 PDF 解析、预期身份认证及负向控制、数据库监听范围、转发连接、数据库及数据表检查、发布 Flag 比较。
- 公开资料对照：[zkrnvkf, HTB - Funnel](https://dev.to/zkrnvkf/htb-funnel-4bmn)；[WillSec, HTB Notes: Funnel](https://willsec.hashnode.dev/htb-notes-funnel)（2024-09-07）。参考其教学顺序，不复制正文，不沿用原题地址、版本、终端截图或 Flag。玩家文档不包含第三方平台名称或链接。
- 提交 `ff076f96306a8745a5bb38df14568d6806756d8b` 补齐关键服务、文件、身份、监听范围及数据库层级的教学叙事；根据当前测试源码和运行断言确认关键事实。用户明确不要求完整交互终端输出；未虚构完整日志。
- 本轮仅修改文档，不改变运行服务、Flag、Quiz 或权限。独立候选身份发现仍不属于已运行验收范围；人工验收状态不改为 reviewed，不宣称新一轮完整玩家 E2E。
