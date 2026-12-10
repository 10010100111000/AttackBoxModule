# Main 上线前探索面与题面复查

基线 main `7bf3f76bd2cd76d98ab4a38f533e086d5086a27b`；审查分支 `audit/main-frontend-review`，衔接 PR #250。本文记录新增的静态复查结果；沿用 PR 的已有核查证据时仍需区分浏览器导航通过与原版页面/兔子洞完整性。

## 范围和当前结论

- 发现 70 个 Lab 目录；课程清单登记 68 台。Crossfit 和 Expressway 在目录中存在但未进入该清单，需补核对其登记策略。Expressway 和 Funnel 是网络服务项目，不添加装饰性网站。
- 本轮按目录扫描玩家题面与手写 Web 源码，抽查明确问题；未逐台运行 68 套 Web 应用，也未对所有原题做截图和路由对照。原版存在而复刻缺失的页面，必须逐项以原版资料和运行行为核对，当前不能把静态无命中写成可上线。
- PR #250 已合入 main（de13337），测试提交214d42b的125项检查全部通过。后续核对六台的正常流程报告和部分截图后，正常页面审查进度在后续提交5145de2完成复验后为68 reviewed、0 partial、2不适用。该进度不表示70台原版页面已逐一对照。
- 关注正常导航、表单处理、业务数据、非攻击入口与返回路径。移动端与多窗口尺寸不进入本次检查。

## 已修复的明确问题

| 项目 | 问题 | 修复与限制 |
| --- | --- | --- |
| Gavel 四份 Challenge | 正文列出完整路径，Quiz 给出字段、函数、配置选择和账户切换方式 | 以业务目标描述各阶段，保留短方向提示。已有 Quiz 标题仍含机制名，待核对历史兼容后处理。 |
| Trick File Disclosure | 直接提供数据库函数、配置路径线索和隐藏站点名称 | 改为运营审计材料目标，保留发现本地域名后的必要访问说明。 |
| Validation | 直接指出保存字段、后续查询、二阶机制、凭据来源和身份切换顺序 | 改为资格赛正常业务及两个身份目标，保留观察业务结果的提示。 |
| Nocturnal ISPConfig | 明示账户密码复用、隧道方式、漏洞编号及管理功能入口 | 改为普通系统用户到系统管理员的目标和内部维护功能方向。 |
| Forge SSH | 明示前置题的私钥位置和登录身份 | 保留可接续同 Lab 的前提，移除材料类型、来源与具体账号。 |
| Era 六份 Challenge | 罗列归档名、管理路由、具体账户、解析参数与配置机制 | 保留各目标名称及本地访问设置，用业务区域和身份区分五类 Flag。 |
| Cursed Stale Policy | CSP 分析示例残留 csp.hackthebox.com 上报地址 | 使用保留的 example.test 示例地址；此处为编辑器样例内容，未声称新增真实报告接收服务。 |

以上 14 份题面逐一对比，Quiz title、answer、kind、match 未改变。课程一致性校验及改动 JS 的语法检查通过。没有修改真实组件、服务认证、漏洞实现、生成器或 Flag 数据。

## 题解同步检查

尝试对 gavel、era、trick、nocturnal、forge、validation 执行现有题解同步器的 --check。旧 Gavel 和 Validation 母稿不含所需 COMMON/STAGE 标记；其余四台缺少 labs/<slug>/writeup.md，因此本轮无法使用该命令验证这六台题解。题解文件本轮未修改，需另核对旧题解维护形式。

## 上线前仍需处理的明确事项

| 优先级 | 项目 | 证据与下一步 |
| --- | --- | --- |
| 已修复 | 旧 Quiz 标题泄露机制 | 用户确认尚未发布；已修正 Gavel、Facts 等 Quiz 标题及本轮50份题面的具体指令，不再保留假设存在的历史记录限制。答案与阶段绑定不变。 |
| 持续核对 | 本地虚拟主机域名 | 本批 Usage、Soccer、Pollution、Oouch 已整套调整并通过正常业务检查；其他项目按实际入口继续核对。本地实验主机名不等于公网请求，后续调整同样需要同步Cookie、回调、测试及发现线索。 |
| 高 | 原版非关键页面的覆盖证据 | 完成每台的原版入口清单、当前页面、处理函数与正常结果对照，记录“原版未证实”的重建内容。现有桌面正常流程通过不自动证明原版所有兔子洞齐全。 |
| 中 | 旧模板的 # 链接信号 | GoodGames 等有模板片段，但主程序已有处理、替换和明确禁用逻辑，需看运行结果才能判死链。模态框、返回顶部和 JS 控件不得误判为缺页。 |
| 持续复查 | 旧题面的方向提示 | 本轮进一步修正50份，包括此前遗漏的 Soulmate、Nocturnal、Trick、Funnel 及多份专项题；保留简短提示。当前未将关键词扫描无命中视为人工全量审稿完成。 |

## 全目录静态核查台账

每行表示本轮已纳入扫描范围。状态“待运行/原版对照”表示尚缺这两类证据，不将零个匹配信号计作通过。题数按 lab front matter 关联文件数计。

| Lab | 清单状态 | Challenge数 | 本轮处理 |
| --- | --- | ---: | --- |
| alert | passed | 1 | 静态纳入；待运行/原版对照 |
| artificial | passed | 2 | 静态纳入；待运行/原版对照 |
| base | passed | 1 | 静态纳入；待运行/原版对照 |
| bashed | passed | 3 | 静态纳入；待运行/原版对照 |
| bike | passed | 1 | 静态纳入；待运行/原版对照 |
| boardlight | passed | 2 | 静态纳入；待运行/原版对照 |
| bountyhunter | passed | 3 | 静态纳入；待运行/原版对照 |
| cap | passed | 2 | 静态纳入；待运行/原版对照 |
| caption | passed | 4 | 静态纳入；待运行/原版对照 |
| cat | passed | 3 | 静态纳入；待运行/原版对照 |
| chemistry | passed | 2 | 静态纳入；待运行/原版对照 |
| code | passed | 3 | 静态纳入；待运行/原版对照 |
| codeparttwo | passed | 3 | 静态纳入；待运行/原版对照 |
| codify | passed | 2 | 静态纳入；待运行/原版对照 |
| conversor | passed | 3 | 静态纳入；待运行/原版对照 |
| cronos | passed | 5 | 静态纳入；待运行/原版对照 |
| crossfit | 未登记 | 3 | 静态纳入；待运行/原版对照 |
| cursed-stale-policy | passed | 1 | 修复示例地址；待运行/原版对照 |
| delivery | passed | 3 | 静态纳入；待运行/原版对照 |
| devvortex | passed | 1 | 静态纳入；待运行/原版对照 |
| django-debug-xss | passed | 1 | 静态纳入；待运行/原版对照 |
| dog | passed | 3 | 静态纳入；待运行/原版对照 |
| down | passed | 5 | 静态纳入；待运行/原版对照 |
| editorial | passed | 1 | 静态纳入；待运行/原版对照 |
| environment | passed | 2 | 静态纳入；待运行/原版对照 |
| era | passed | 6 | 修复题面；待运行/原版对照 |
| expressway | 未登记 | 2 | 网络服务，Web 不适用 |
| facts | passed | 3 | 静态纳入；待运行/原版对照 |
| forge | passed | 5 | 修复题面；待运行/原版对照 |
| funnel | passed | 1 | 网络服务，Web 不适用 |
| gavel | passed | 4 | 修复题面；待运行/原版对照 |
| goodgames | passed | 1 | 静态纳入；待运行/原版对照 |
| guardian | passed | 1 | 静态纳入；待运行/原版对照 |
| hacknet | passed | 3 | 静态纳入；待运行/原版对照 |
| health | passed | 3 | 静态纳入；待运行/原版对照 |
| htb-headless | passed | 3 | 静态纳入；待运行/原版对照 |
| imagery | passed | 2 | 静态纳入；待运行/原版对照 |
| inject | passed | 1 | 静态纳入；待运行/原版对照 |
| intense | passed | 1 | 静态纳入；待运行/原版对照 |
| ledger | passed | 3 | 静态纳入；待运行/原版对照 |
| nibbles | passed | 3 | 静态纳入；待运行/原版对照 |
| nocturnal | passed | 4 | 修复题面；待运行/原版对照 |
| nodeblog | passed | 3 | 静态纳入；待运行/原版对照 |
| oouch | passed | 3 | 静态纳入；待运行/原版对照 |
| openadmin | passed | 3 | 静态纳入；待运行/原版对照 |
| outbound | passed | 4 | 静态纳入；待运行/原版对照 |
| overgraph | passed | 4 | 静态纳入；待运行/原版对照 |
| pebbles | passed | 1 | 静态纳入；待运行/原版对照 |
| perfection | passed | 2 | 静态纳入；待运行/原版对照 |
| photobomb | passed | 3 | 静态纳入；待运行/原版对照 |
| pollution | passed | 3 | 静态纳入；待运行/原版对照 |
| precious | passed | 1 | 静态纳入；待运行/原版对照 |
| previous | passed | 5 | 静态纳入；待运行/原版对照 |
| principal | passed | 3 | 静态纳入；待运行/原版对照 |
| race | passed | 2 | 静态纳入；待运行/原版对照 |
| sau | passed | 1 | 静态纳入；待运行/原版对照 |
| shared | passed | 4 | 静态纳入；待运行/原版对照 |
| shocker | passed | 3 | 静态纳入；待运行/原版对照 |
| soccer | passed | 1 | 静态纳入；待运行/原版对照 |
| soulmate | passed | 6 | 静态纳入；待运行/原版对照 |
| strutted | configured | 2 | 静态纳入；待运行/原版对照 |
| titanic | passed | 4 | 静态纳入；待运行/原版对照 |
| trick | passed | 4 | 修复题面；待运行/原版对照 |
| underpass | configured | 3 | 静态纳入；待运行/原版对照 |
| union | passed | 3 | 补充赛事信息页；本轮实际 Chromium 与三阶段 E2E 通过，扩展依据见下文 |
| usage | passed | 4 | 静态纳入；待运行/原版对照 |
| validation | passed | 1 | 修复题面；待运行/原版对照 |
| wondercms-xss | passed | 1 | 静态纳入；待运行/原版对照 |
| yummy | passed | 2 | 静态纳入；待运行/原版对照 |
| zipping | passed | 3 | 静态纳入；待运行/原版对照 |

## 后续验收记录要求

每台以常规学员入口逐个点击主要导航、内容链接及表单，并验证后端处理、持久化和返回路径。记录原版来源、自然发现入口、当前结果和修复提交。原版资料缺失时明确重建依据。正常业务检查以普通账号和正常数据运行；取旗验证独立于正常页面审查，发生认证或路由变更时重新核对该 Lab 的原有 E2E。

## 后续修复：Union 正常探索面与审查失败诊断

按用户补充要求，允许根据当前站点组成补充符合业务的正常页面。Union 资格赛首页原先主要只有资格检查表单，本轮增加 Rules、Schedule、Updates 三类赛事内容，与资格检查和挑战页面共用导航，均可返回报名入口。这些是按当前赛事业务推断的重建扩展，未声称经原版页面逐项证实。使用原有 Bootstrap，未增加服务；信息页采用固定内容和显式选择表，未知或非字符串选择返回可读 HTTP 404。

在本地隔离 Docker 网络构建并启动最终 Union 镜像。实际桌面 Chromium 检查通过：三条导航、内容、返回路径、未知/异常选择，以及既有资格检查、挑战提交和授权页面。导出并检查规则、公告截图。原有独立非特权客户端对同一目标完成三阶段 E2E，精确匹配仓库现有 qualifier、User、Root 标记。构建时使用临时 Dockerfile 和只读 CA secret 适配当前云环境代理，TLS/签名验证保持启用；仓库 Dockerfile 仅增加新 PHP 文件语法检查。攻击端复制脚本显式设置只读文件权限，避免受检出文件权限影响而让非特权用户无法运行。

另清理 Down（两份）、Inject、Cap、Photobomb、Conversor、Pebbles、BountyHunter、Nibbles 共九份题目的具体工具、参数或机制提示，保留方向性 hint。对比确认 Quiz title、answer、kind、match 和 Lab 绑定一致。

上一提交的远程 CI 发现并诊断三项失败：

- OverGraph 的审查脚本期待并不存在的“OneGraph Solutions”标题；实际标题是“Make your data work together.”。更新选择器，以实际首页 HTML 和 CSS 在桌面 Chromium 验证标题、Services/Company 栏目锚点及管理入口目标。完整应用后台流程仍等待新 CI。
- Guardian 的匿名访问按实现会 302 跳转登录，原脚本却期待 403。增加已登录学生必须得到 403 的检查；退出后分别验证 302 Location、最终登录页面及密码输入。脚本语法检查通过，完整环境验证等待新 CI。
- Titanic 的构建失败为 Ubuntu jammy-updates 镜像同步期间索引大小/哈希不一致。保留签名与哈希校验，已请求仅重跑失败 job，结果待核。

本轮没有完成全部 70 台的运行复查，其余台账仍按各自证据保留状态。


## 平面目录与实际解析器复查

全部185份题面已按 AttackBox 当前导入规则平面化，并用真实文件发现器和解析器确认185份全部成功解析。同时修复15份平台不支持的难度值，以及一个会被误识别为题目的根目录说明文档。目录调整和首次发布说明见[平面化报告](CHALLENGE_FLATTENING_REVIEW.md)。这属于导入兼容核查，逐台运行复查仍按原台账记录。

## 合并前 CI 失败修复

合并前诊断提交 5ddf9b3 的四个失败项。Principal 与 Strutted 是 Maven Central 返回 429，已重跑失败 job。GoodGames 的原 Volt 上游仓库不可访问，已找到保留相同 Git 提交及 tree 的公开 fork，并在本地 Docker source stage 验证固定提交和所需模板；构建保持证书验证，增加 checkout SHA 与固定提交的精确比较。OverGraph 的视图容器实际是 `<div ng-view>`，原测试使用 `ng-view` 标签选择器，已修正为属性选择器 `[ng-view]`，并在点击后等待对应业务标题出现。全套远程结果按最新提交继续跟踪，未跳过失败断言或放宽权限。


OverGraph 的完整玩家 E2E 会向管理员收件箱留下消息，原工作流随后才运行正常页面审查，导致“空收件箱”检查失败且正常业务截图包含攻击阶段内容。现将正常业务审查移到同一新实例的玩家 E2E 之前，保留原空状态断言和完整四阶段利用验证，避免通过删除真实数据或放宽断言掩盖状态问题。


合并前的通用镜像矩阵还发现 Guardian 的默认构建阶段错误：Dockerfile 最后一个阶段是 php-patched-control，通用发布工作流没有指定 target，会生成对照测试镜像并立即退出。现将该对照阶段移到 runtime 之前，使默认构建阶段为真实 runtime；两个显式对照阶段的名称和内容、runtime 的内容均保留。专用 Guardian 测试原本显式构建 runtime，因此未发现这个默认发布入口问题。

## Usage 历史依赖公告核对

最终矩阵仅 Usage 的依赖构建失败，Composer 报告固定 Laravel 10.18.0 新增 22 条公告；逐项与 Packagist laravel/framework 公告源核对后加入显式 ID 清单。继续本地解析发现该框架要求的 Carbon 2.x 另有 3 条阻断公告，亦与 nesbot/carbon 公告源逐项核对。保留全局 advisories.block=true、框架 10.18.0 和 Laravel-admin 1.8.19 固定值、依赖完整性及 TLS 检查。本地使用相同 app-build 阶段并以只读 CA secret 适配 Cloud 代理，Composer 解析、资源发布、autoload 及应用 PHP 语法检查通过。未声称这25条额外公告都属于本课程的独立考点。

## 未发布版本后续复查（2026-12-10）

用户确认内容尚未发布到网站，取消记录迁移待办，删除临时路径映射与旧路径表。Quiz 标题可直接修正，仍保留答案、题目类型、匹配规则、阶段数量／顺序及Lab绑定。

| 项目 | 本轮实际结果 | 验证与限制 |
| --- | --- | --- |
| 题面与Quiz | 修正50份、关联23台Lab；删除具体参数、凭据来源、隐藏路径、工具版本、绕过条件与完整操作顺序；保留目标和短方向提示 | 实际AttackBox发现器／解析器185份全部成功；逐项核对所有185份答案、类型、匹配规则、阶段顺序及Lab绑定不变；Facts 1.1.0既有发布校验通过 |
| Gavel、Facts | 取消具体注入机制、Runkit、Facter等泄题标题，概念题改为已完成审查后的事实确认 | 既有概念题答案和各Flag保持不变，不修改Lab功能 |
| Bashed公开文章 | 删除直达隐藏开发目录的链接与明文路径，保留项目介绍、上游项目链接、正常导航和真实反馈入口 | 核对[0xdf原题公开资料](https://0xdf.gitlab.io/2018/04/29/htb-bashed.html)，原资料显示文章后仍需独立目录发现；这些页面依旧是重建页面 |
| Bashed正常业务 | 桌面Chromium 44项通过，5张截图；抽看文章及留言结果；真实联系处理器保存1条有效留言，无效请求未写入 | 使用PHP8.1开发服务器，仅加载公开页面和真实联系处理器；未运行完整Apache/PHP7.2靶机、目录索引或玩家利用链；临时容器已删除 |
| 六台待核桌面证据 | Yummy、Principal、Titanic、Facts、Crossfit、Guardian 的PR #250正常流程报告通过，并抽查对应截图 | 证据链接、各报告检查数和实际抽查页面见FRONTEND_REVIEW_TRACKER.md；未重新运行这些完整靶机，也未声称逐页原版对照完成 |
| OverGraph截图 | 发现公告页截图停留在管理首页，以及公告截图包含阶段标记；新增目标页面／数据等待、公告增删数量检查和截图正文遮蔽 | 仅修改审查脚本；真实页面、种子与权限不变。语法检查通过；后续5145de2完整目标正常流程通过，新公告页及增删后三张截图均已核对，正文遮蔽生效 |
| HTB链接 | 已检查仓库内HTML/PHP/EJS/ERB/Jinja/Vue/JSX/TSX页面的原平台品牌和URL字样，未匹配到实际原平台链接 | 构建时下载的上游页面和运行时生成内容需另核；本地`.htb`虚拟主机仍按原待办保留，不把它们等同于公网原平台链接 |

50份题面关联Lab：base、bountyhunter、cap、chemistry、conversor、cronos、django-debug-xss、dog、facts、forge、funnel、gavel、htb-headless、nocturnal、openadmin、pebbles、photobomb、precious、soulmate、trick、underpass、union、wondercms-xss。

28套已配置题解同步检查通过，课程一致性检查通过。既有Flag种子和版本Manifest均未修改。上述结果不替代全量原版页面对照、后续完整目标复验或镜像发布验收。

补核 main 独立任务发现 Principal 的角色断言存在时序问题：[run #48466892532](https://github.com/10010100111000/AttackBoxModule/actions/runs/48466892532) 刚跳转仪表板即读取异步加载的角色，未等角色资料返回。现分别等待USER和MANAGER精确文字，并等待完整三条公告。没有修改角色权限或放宽预期；后续[run #48471160799](https://github.com/10010100111000/AttackBoxModule/actions/runs/48471160799)正常页面11项全部通过；分析员和经理截图均已核对，修复已完成验证。

最后补核：提交5145de2的OverGraph正常页面25项检查及完整工作流通过，[run #48471160650](https://github.com/10010100111000/AttackBoxModule/actions/runs/48471160650)的公告页、创建后、删除后三张新截图均已检查：路由内容正确，正文遮蔽生效，原公告仍保留。Bashed本轮远程完整靶机工作流也通过，[run #48471160848](https://github.com/10010100111000/AttackBoxModule/actions/runs/48471160848)补充了本地公开页面检查之外的既有验收证据。当前正常页面台账为68 reviewed、0 partial、2不适用；全部原版页面和兔子洞逐台对照、部分本地`.htb`域名整套调整、首次平台发布仍未完成。

## 本地域名与正常探索面后续批次（基线84b5e43）

本批统一 Usage、Soccer、Pollution、Oouch 的实验 Web 地址到保留的`.trytopwn.test`命名空间，同时核对服务器路由、跳转、应用默认值、初始化资料、Cookie域、OAuth回调、内部浏览器白名单、健康检查、CI网络别名、题面和题解。原版研究观察中的`.htb`域名仍作为历史事实保留；没有批量改动D-Bus等非DNS标识。没有增加公网依赖。

| Lab | 本批改动 | 必须补核的正常路径 |
| --- | --- | --- |
| Usage | Nginx默认跳转、两类Laravel域名路由、APP_URL及成员地址一致；题面只提供公开入口 | 默认跳转保留路径和查询、注册登录会话、博客评论、账户退出；管理域名不出现在公开导航 |
| Soccer | 两个vhost、健康检查与既有客户端一致；公开站补News、两篇报道、Season Guide、Stadium及共同导航 | 六个公开页面与内部链接、票务站隔离、注册、真实比赛资料、本人票号WebSocket校验与重新登录后的持久化 |
| Pollution | Apache、MyBB安装及种子配置、父Cookie域、业务附件和三站入口一致 | Collect普通业务、MyBB注册登录和附件权限、Developer普通登录导航退出 |
| Oouch | 两应用基础地址、内部解析、OAuth客户端回调和后台浏览器可访问主机一致 | 两站账户流程、真实授权确认、本人账户关联、OAuth登录及会话域 |

Soccer公开页原先只展示两条报道标题和资讯介绍，没有可点击内容。本批根据当前俱乐部业务补充静态内容页，沿用现有视觉风格，不伪称原版页面已恢复，也不向公开页加入隐藏票务域名或管理入口。新增内容只有HTML/CSS，不引入新服务。原题资料参考[0xdf Soccer](https://0xdf.gitlab.io/2023/06/10/htb-soccer.html)，当前两站结构与复刻边界仍以Lab README为准。

静态阶段已通过：实际AttackBox解析185/185、全部题目Quiz标题／答案／类型／匹配规则不变、课程一致性、Oouch版本Manifest与绑定、三个已配置Lab的题解同步、变更Python和工作流语法。Usage旧题解未配置COMMON/STAGE标记，本批直接同步其中的访问域名，不宣称该Lab通过新题解同步器。既有Flag种子与Manifest未改变。完整目标上的正常业务、浏览器截图与构建验证仍待本批CI结果，暂不把域名替换完成计为运行通过。

本地补核：实际桌面Chromium浏览Soccer六个公开静态页面，检查29处本地链接和三条主导航，导出六张截图并抽查首页／球场页。六页及公共CSS合计10807字节。该检查使用临时静态HTTP服务，只证明内容、链接和渲染；未代替Nginx虚拟主机隔离、票务会话或数据库／WebSocket验收。临时服务已停止。

### 四台完整目标正常业务证据

应用／测试提交a7835f7的四台正常流程均通过：

| Lab | CI证据 | 核对结果 |
| --- | --- | --- |
| Usage | [normal business #48475246698](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246698) | 真实Laravel/MySQL目标通过默认虚拟主机跳转及查询保留、注册登录、文章／评论、恢复功能正常反馈、退出与会话目标域检查 |
| Soccer | [normal desktop #48475246971](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246971) | 117项正常检查通过；真实Nginx目标六页导航及链接、票务站隔离、比赛资料、本人注册和真实WebSocket票号校验、Cookie域、退出和票号持久化通过；抽查首页／票务截图 |
| Pollution | [normal desktop #48475246702](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246702) | 60项通过，包含三站正常账户、MyBB附件权限与Developer导航退出；抽查已遮蔽阶段标记的Developer首页截图 |
| Oouch | [normal desktop #48475246457](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246457) | 143项通过；新域名上的真实授权确认、本人两站账户关联、回调和再次OAuth登录通过；抽查关联成功后的普通用户资料截图 |

以上正常浏览器检查没有提交漏洞利用或读取Flag。既有组件、授权缺陷、Flag种子与答案保持不变。完整PR合并门禁另按最终提交检查，不以此表替代最新CI状态。

检查同时发现 Delivery 工作流使用全仓库固定并发组`delivery`，本PR因课程清单变化触发的检查被其他分支任务取消。并发组改为包含`github.ref`，保留同一分支取消旧任务的行为，防止不同PR／main互相取消。没有修改Delivery靶机或验收内容。
