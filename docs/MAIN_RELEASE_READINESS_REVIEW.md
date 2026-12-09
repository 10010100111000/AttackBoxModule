# Main 上线前探索面与题面复查

基线 main `7bf3f76bd2cd76d98ab4a38f533e086d5086a27b`；审查分支 `audit/main-frontend-review`，衔接 PR #250。本文记录新增的静态复查结果；沿用 PR 的已有核查证据时仍需区分浏览器导航通过与原版页面/兔子洞完整性。

## 范围和当前结论

- 发现 70 个 Lab 目录；课程清单登记 68 台。Crossfit 和 Expressway 在目录中存在但未进入该清单，需补核对其登记策略。Expressway 和 Funnel 是网络服务项目，不添加装饰性网站。
- 本轮按目录扫描玩家题面与手写 Web 源码，抽查明确问题；未逐台运行 68 套 Web 应用，也未对所有原题做截图和路由对照。原版存在而复刻缺失的页面，必须逐项以原版资料和运行行为核对，当前不能把静态无命中写成可上线。
- PR #250 的桌面审查仍在进行。其正文中的 61 completed、7 partial 是审查进度，不能替代课程清单或本轮运行证据。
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
| 高 | 旧 Quiz 标题泄露机制 | Gavel 的既有标题包含具体技术名；PR 原报告另记录 Facts 标题问题。兼容策略要求保留已发布身份字段，需确认进度映射再修改。 |
| 高 | HTB 域名与本地虚拟主机混用 | Usage、Soccer、Pollution、Oouch 等仍使用 .htb 配置或默认 URL。部分是 hosts 映射的本地实验主机，不是公网请求；迁移时需同步 Cookie、回调、配置、测试、题面和必要发现线索，不能只批量替换链接。 |
| 高 | 原版非关键页面的覆盖证据 | 完成每台的原版入口清单、当前页面、处理函数与正常结果对照，记录“原版未证实”的重建内容。现有桌面正常流程通过不自动证明原版所有兔子洞齐全。 |
| 中 | 旧模板的 # 链接信号 | GoodGames 等有模板片段，但主程序已有处理、替换和明确禁用逻辑，需看运行结果才能判死链。模态框、返回顶部和 JS 控件不得误判为缺页。 |
| 中 | 本轮以外的旧题面 | 已初筛全部关联题面，Down、Inject、Photobomb、Conversor 等仍有参数处理或工具特定提示，需逐项核对是否为合理方向提示。 |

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
| union | passed | 3 | 静态纳入；待运行/原版对照 |
| usage | passed | 4 | 静态纳入；待运行/原版对照 |
| validation | passed | 1 | 修复题面；待运行/原版对照 |
| wondercms-xss | passed | 1 | 静态纳入；待运行/原版对照 |
| yummy | passed | 2 | 静态纳入；待运行/原版对照 |
| zipping | passed | 3 | 静态纳入；待运行/原版对照 |

## 后续验收记录要求

每台以常规学员入口逐个点击主要导航、内容链接及表单，并验证后端处理、持久化和返回路径。记录原版来源、自然发现入口、当前结果和修复提交。原版资料缺失时明确重建依据。正常业务检查以普通账号和正常数据运行；取旗验证独立于正常页面审查，发生认证或路由变更时重新核对该 Lab 的原有 E2E。
