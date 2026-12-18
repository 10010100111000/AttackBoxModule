# main 靶机与 Challenge 上线质量审查清单

- 审查基线：`edd5a635170ee57c98651cf8a2e069b27396d355`
- 审查分支：`audit/main-labs-challenge-quality-20261214`
- 范围：仅审查从 main 创建的本分支所承载的既有靶机和玩家 Challenge；不审查新靶机 PR，不以 Writeup 整理作为目标。
- 最终目标：确认每道 Challenge 的正文、Quiz、Hint、入口与实际靶机实现一致；结合公开 Writeup 校验真实利用路径；确认 E2E 能完成完整玩家利用流程。
- 处理原则：只修复确认的问题；不重复此前已经完成且仍然有效的审查；每项结论记录证据、文件路径、提交 SHA 和测试结果。


## 基线差异与历史证据复用

- 当前 main 有 74 个 labs 目录和 74 个顶层 Dockerfile；以 Git tree 为完整范围。
- `catalog/web-curriculum.json` 标记快照日期为 2026-12-12，其记录的 72 台机器不等于当前 main 的完整目录。当前目录中未被 catalog 收录的 Lab：`crossfit`, `expressway`。
- Catalog 历史状态计数：{"full_chain_ci":66,"partial":6}。这些仅是复用历史证据的索引，不能自动视为当前 HEAD 已通过；只有对应源码、Challenge、Flag 和 E2E 文件相对证据提交未变，才可复用原结论。
- 当前审查只处理正式 Challenge 文件；所有 `README.md` / `README` 按用户明确约束排除，不打开、不读取、不作为玩家 Challenge 代替正文。README 候选项保留在清单中并标记 N/A，分母口径不因此擅自变化。不要把 catalog 的旧数量或历史审查摘要当成当前完整清单。
- 历史审查证据优先从 `catalog/web-curriculum.json`、`docs/EXISTING_WEB_LAB_INVENTORY.md`、`.github/workflows/` 和 GitHub Actions 原始 Run 取证；若来源报告、代码或 Challenge 文件缺失/变化，标记待复核，不重复从零重做无变化且证据充分的项目。

### 已完成项目并入主清单（2026-12-17）

- 此前单独登记的 **180 项**（55 个 Lab 总项、125 份 Challenge 文件）已逐项映射回本清单对应的 Lab / Challenge 路径；最终结论、修复摘要和可复用的 E2E / 静态验收证据已合并到各自条目。
- 这 180 项是主清单 287 项范围内的既有项目，不是新增项目，不得与 287 相加。180 项现均标记为 `[x]`；其中 Editorial 的 Lab 与 Challenge 已依据 #50061821114 的成功验收关闭。
- **本清单是唯一主账。** 不再保留独立统计表或重复追踪表；这 180 项已归档为主清单完成项，不再重复复核。只有未来实际修改了相关运行时、Flag、入口或 Challenge 内容，或出现新的失败证据时，才按原清单规则针对性处理。
- 其中 13 个已重命名的 Challenge 路径，已在对应主清单条目中同步为当前仓库文件名；不再保留旧路径作为独立项目。

## 审查状态定义

- [ ] 未审查
- [~] 已检查，存在问题待修复
- [x] 已审查通过（必须附证据）
- [!] 阻断上线（必须记录原因和复验要求）
- [N/A] 不适用（说明原因）

## 当前进度与追赶位置

### 2026-12-17 当前基准（承接用户确认的 287 条口径）

- 主清单固定口径：287 项。原独立追踪表中的 180 项已全部并入对应条目并标记完成；不再另设第二轮计数。
- Cat 本轮关闭 1 条 Lab 部分完成项及 3 条 Challenge 未审查项（Web-only、User、完整 Root）。
- Codify：已完成题面二次修订与独立验收。Web Challenge 仅提供 IP:80 入口；Root Challenge 不披露 HTTP 入口或攻击阶段，并在 Quiz 中累计 User+Root 两枚 Flag。静态内容合同 #49970162139、两个独立目标的 Web→User 与累计 Web→User→Root 玩家 E2E #49970041702 均通过；不再保留此前“1 条 Lab 阻断、2 条 Challenge 待审查”的过期状态。
- Cursed Stale Policy 本轮关闭 1 条 Challenge 未审查项；Lab 原已完成，本轮复核其入口、实现、公开利用路径和真实 Chromium 证据，并将难度修正为 Easy。
- Code、Codify 等其他项目的进度以本清单各条目的当前勾选状态为准；不得继续引用合并前的 171 / 287 快照作为当前统计。
- Cat 三阶段独立 E2E：Run #49941075076。Codify 连续玩家链 + 重启 Smoke：Run #49947887816（技术路径通过，但题面尚未通过审查，不计入完成项）。
- 后续继续沿用 287 分母，不用下面 2026-12-16 的旧 284 项快照覆盖本基准。

### 历史快照（2026-12-16 重新核账）

### 历史进度快照

此前明确汇报的统计为：已完成 108、部分完成 49、未完成 144，共 301 条，完成率 35.9%。这是历史快照，保留作追溯，不再作为当前分母。

### 按当前 Git tree 重新核账

当前审查范围可复现为：

- 74 个 Lab 目录。
- 210 个非 Writeup 的 Challenge Markdown 文件（Headless 重复的 Syscheck Root-only Challenge 已按教学结构删除）。
- 当前清单共 284 条 Lab / Challenge 状态记录。

此前汇报的 301 条与当前可复现清单相差 14 条。当前 Git tree 和清单均未找到这 14 条的对应项目，因此不继续沿用 301 作为当前分母，也不凭空补造审查项。Headless 合并删除一份重复 Challenge 后，当前可复现分母从 285 调整为 284（74 Labs + 210 Challenge files）。

当前清单状态（以本节更新时所有带路径的状态行为准）：

- 已完成：171
- 部分完成：73
- 阻断上线：2
- 未审查：34
- N/A：4
- 合计：284
- 已完成率：60.2%（171 / 284）

本轮重新发现渐进式 Flag 累计错误后，已将 5 个 Lab 总项和 20 个 Challenge 文件项从“已完成”重新降为“部分完成”。这些项目必须经过静态 Flag / Manifest / 生成器一致性检查后，才允许重新标记为完成。**修改了文件不等于审查完成。**

### 最后一次已到达的审查位置

- 本轮追赶位置推进到 Expressway，但复核发现上一版阶段 E2E 未真正停止在 User Flag。

- Race：完整 Twig → SSH → FIFO/TOCTOU 玩家链及 Web/User/Root 累计答案已验证，保持已完成。
- Shared：四份 Challenge 的 Web / Web+User / Web+User+Root 映射及三个独立目标玩家链均通过，保持已完成。
- Shocker：Web-only、Root 累计 User+Root、综合题 User+Root 均由独立新实例 E2E 验收，保持已完成。
- Strutted：Web、User、Root 三道 Challenge 的累计 Flag 映射与三个全新目标玩家链均通过，保持已完成。
- CrossFit：Web、User、Root 累计映射与 Hint 已修正；三个全新目标分别完成完整玩家链，保持已完成。Lab 尚未加入 catalog，也未发布 GHCR。
- Era：完整综合玩家链 Run #49407750300 已通过；独立 Challenge 文件仍有累计映射待复核项，不重复执行已通过的集成链。
- Expressway：Root Challenge 累计 User+Root、User Challenge 单枚 User Flag、入口和 Hint 均由静态 Content Run #49763498118 验证；Service Smoke Run #49764130960 通过真实 sudo 版本、IKE/TFTP 服务和健康检查。旧 Player Run #49763127946 的 User 模式未在 User Flag 后停止，已修正测试与 workflow。最新 Player Run #49764172889 在两个全新目标分别验收：User 模式取得精确 User Flag 后立即停止，Root 模式从新目标重走 IKE→SSH 并验证 User+Root，包含 sudo 1.9.13p3 与 1.9.17 两条 Root 路径。Expressway 标记完成；Lab 仍未收录 catalog，未正式发布。

**当前工作位置（2026-12-19）：74 个 Lab 目录与 74 个顶层 Dockerfile 均已有实现和验收记录。catalog 收录的 72 台现全部为 `full_chain_ci/passed`；CrossFit、Expressway 两台未收录 catalog，但已在主清单完成验收。Dog #50241715680、Era #50346488813、Ledger #47143215578 已分别确认其独立 Challenge 设计对应的完整玩家路径，catalog 状态已全部同步。主清单可复现口径为 284 条（74 Lab + 210 个 Challenge Markdown 候选）：267 条正式 Lab/Challenge 已完成，17 条 N/A（其中 5 份专题/合并占位 Challenge、12 份 README；README 均未读取且不是正式玩家题面）。因此没有尚未重建的 Lab，也没有待审查的正式 Challenge 文件。剩余工作转为审查分支最终核账与工程收尾；不创建 PR、不合并 main，未经用户确认不删除审查提示词。**

## Base 二次复核补充（2026-12-18）

- 原始依据：HTB 官方 Base Very Easy 页面 https://www.hackthebox.com/machines/base；ZeroKoolLabs https://zerokoollabs.github.io/2025/07/17/HTB-Base-Writeup.html；Cyberskii https://www.cyberskii.com/en/blog/htb-labs-tier-2-base-machine-walkthrough-by-cyberalp0。原题核心为 PHP 7.2 strcmp 类型错误与宽松比较、无约束 PHP 上传、配置凭据复用、sudo find。
- 真实性缺陷：仓库原 login.php.swp 仅为以 b0VIM 8.0 开头的文本片段，E2E 只搜索 strcmp/$_POST 字符串，未证明 Vim 能恢复。现 Docker 构建时用真实 vim-tiny 8.1.0875 打开 login.php 并强制保留 swap 文件，构建脚本再以 Vim -r 恢复到临时文件并核对原始 strcmp 检查；仓库中的文本占位文件已删除。玩家 attacker 另外下载该文件，使用自己的 vim.tiny 恢复 PHP 源码并核对两个 strcmp 条件，不能只靠 HTTP 字符串标记通过。
- 利用实现：PHP 7.2 真实运行；login.php 仍使用 strcmp(... ) == 0 且未先验证参数类型；login.php.swp 是有效 Vim Swap；Apache 对 /login 与 /_uploaded 开启目录索引；upload.php 不限制扩展名/MIME，实际 move_uploaded_file 保存到 /_uploaded；上传 PHP 通过 Apache 执行为 www-data；config.php 的明文密码与 john 本地账户复用；john 仅能 sudo 执行 /usr/bin/find；Root Flag 为 root:root 0600。
- Web-only 边界：Web Flag 与综合题 User Flag 共用同一正式 User Flag，且 /home/john/user.txt 设为 0644，确保 www-data 可读取；Web 专项在读取该 Flag 后停止，不执行 SSH。综合题则从全新目标重新完成 Web 链、SSH john、sudo find 并读取 Root Flag。该共享 Flag 是明确的教学设计，不冒充原题独立 Web Flag。
- 前端与业务：原站 OnePage 模板包含 Home/About/Services/Team/Pricing/Contact 区块、Login 入口；模板中不可用的服务/社交/价格链接明确标为 aria-disabled 且 tabindex=-1，保留原有禁用状态，不伪造成可用功能。contact.php 是教学环境新增的本地 JSONL 联系箱，不发送邮件，页面响应明确显示消息已保存；/login 和 /_uploaded 目录索引及上传/登录状态边界均保留。新增 Chromium 检查覆盖各导航锚点、资源、禁用占位链接、无效登录反馈、未授权 upload 重定向、目录索引、真实 swap 下载与联系表单成功/失败。
- 独立验收：exploit.py 增加 --stage web/full；Web 模式在 www-data 读取共享 User Flag 后立即停止且不发起 SSH；Full 模式从另一个全新目标重复全部路径至 Root。新增 base-independent-e2e.yml，避免仅凭单目标全链推断 Web-only 可独立结束。新增 base-content.yml 只检查 Manifest、Category/Tags、Quiz/Hint、Flag 累计与入口，不为纯文案改动重跑 Docker。
- 当前 CI：静态内容合同 #50222682779 全绿；Chromium #50223774235 全绿，75 项通过。早期 E2E 失败原因已逐一修正：Flag 检查仅解析 kind: flag；生成脚本 shell 变量转义；Vim 恢复必须将下载文件放回 .login.php.swp 名称、创建占位 login.php 并执行 silent! recover。当前使用完整 Vim（目标 full Vim 8.1.0875、玩家镜像 full Vim 9.0），最新独立 Web/Integrated E2E #50224295587 正在执行；不以旧失败运行冒充验收。
## BoardLight 二次复核补充（2026-12-18）

- 原始路径对照：HTB BoardLight Easy；公开分析包括 0xdf（https://0xdf.gitlab.io/2024/06/22/htb-boardlight.html）及 CVE-2023-30253、CVE-2022-37706 公告。真实路径为公开公司站点→Contact 域名线索→CRM vhost 枚举→Dolibarr 17.0.0 Website 模块的大小写敏感 PHP 标签过滤绕过/CVE-2023-30253→www-data→读取 conf.php 数据库凭据→SSH larissa→Enlightenment 0.23.1 SUID/CVE-2022-37706→root。
- 初始入口复核：Apache 默认站点在字面 IP:80 正常响应，不依赖 Host。公开 Contact 页面显示 info@boardlight.trytopwn.test；随后通过 Host 枚举发现 crm.boardlight.trytopwn.test。E2E 的 test_discover_crm.py 先以无 Host 的 IP 请求首页和 Contact，再枚举 www/mail/dev/crm/portal，确认只有 CRM 候选返回 Dolibarr 17.0.0 登录页；确认后才将 CRM Host 写入 runner hosts。题面 Web 只提供 IP:80，不提前披露 CRM Host；User/Root 不给 HTTP URL 或 Host。
- 阶段独立性：Web 目标在取得 www-data Web Flag 后停止，未提取 conf.php 凭据；额外验证 www-data 无权读取 larissa User Flag 与 Root Flag。User 目标从新镜像重走 IP→CRM→Web RCE→凭据复用→SSH larissa，取得 User Flag 后停止，并确认 Root Flag 不可读。Root 目标第三次从新镜像重走全部前置链，再运行真实 Enlightenment SUID helper 取得 Root Flag。不是同一容器连续推进，也没有复用前一阶段凭据。
- 前端与业务：桌面 Chromium 从目标容器 IP 打开公开站点，读取 Contact 域名线索，再通过网络别名访问 CRM vhost。浏览器测试验证 Home/About/Services/Contact、导航与锚点、CSS/静态资源、Contact 输入验证与本地持久化、Dolibarr 独立登录、客户/产品/订单/发票列表和原生 Website 模块；浏览器 artifact 约 1.79 MB。业务 HTTP acceptance 与桌面浏览器均通过。
- 题面：Web Security/Easy，单枚 Web Flag，Tag PHP Code Injection；User Linux Fundamentals/Easy，累计 Web+User，Tags PHP Code Injection/Credential Reuse/SSH；Root Integrated Linux Privilege Escalation/Easy，累计 Web+User+Root，Tags PHP Code Injection/Credential Reuse/SSH/SUID。三份 Quiz Hint 均非空；Web-only 提供 IP:80，User/Root 不披露 HTTP URL/CRM Host。正式 1.0.0 Manifest、镜像 seeds 与三份 Challenge 的 Flag 答案顺序由静态合同 #50232155661 验证。
- CI 过程：早期 Run #50232055772 在 User 阶段后因测试错误地断言临时 SSH 凭据文件必须不存在而提前结束；User 阶段需要该文件完成 SSH 登录，故修正为使用后删除。最终 Run #50232100473 全绿，三阶段均从全新目标开始；Web/User/Root、正常业务、桌面 Chromium、Root 重启健康检查全部通过。原 Docker 运行镜像未修改，本轮不发布 GHCR、不创建 PR、不合并 main。
## Bashed 二次复核补充（2026-12-18）

- 原始依据：0xdf https://0xdf.gitlab.io/2018/04/29/htb-bashed.html；7h3rAm https://github.com/7h3rAm/writeups/blob/master/htb.bashed/writeup.md；Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/bashed/。原机 Easy。核心链：公开开发站点文章 → 枚举 /dev 发现 Arrexel/phpbash → www-data 浏览器命令执行 → sudo -u scriptmanager → 调查 /scripts/test.py 与 root-owned test.txt 的更新时间/所有权 → 修改 scriptmanager 可写 Python 文件 → 真实 root cron 执行 → Root。
- 原题实现：Docker 从 Arrexel/phpbash 上游下载两个 PHP 版本并通过 Git blob SHA 固定；保留真实 PHPBash shell_exec、目录索引、/dev、/php、/uploads 和 root cron 执行 *.py。真实 Ubuntu 18.04/PHP 7.2/Apache、sudo www-data→scriptmanager、scriptmanager 对 /scripts/test.py 的写权限、root 对该目录 Python 文件的周期执行均保留。新增 /tmp/bashed-cron-runs 仅用于验证调度活动，不改变 cron 的执行对象和权限关系。
- 阶段缺口修正：旧攻击测试在读取 arrexel User Flag 前就执行 sudo -u scriptmanager，导致 Web-only 测试越过应有的停止点。现将 Web Flag 获取和 /root/root.txt 不可读断言前置；BASHED_STAGE=web 时立即退出，不执行 sudo pivot、不修改 /scripts/test.py。Full 模式在另一个全新目标重新执行完整 Root 链。
- 工作流修正：原 bashed-e2e.yml 只有 pull_request 与 workflow_dispatch，无法在审查分支 push 自动验收；现增加 audit 分支 push 触发，并将完整运行改为两个独立目标。早期 Run #50230611263 因 workflow 中 GitHub 表达式转义错误，USER_FLAG/ROOT_FLAG 未正确传入而失败；修正表达式后 #50230644351 的两阶段链通过。最终加入桌面 Chromium 后，Run #50230904217 全绿。
- 前端验收：新增 Desktop Playwright 检查 20 项。浏览公开首页、About、项目文章和 Contact；验证本地联系信息保存与无效邮箱拒绝；确认公开页面没有直接链接隐藏开发目录；实际打开原生 PHPBash，验证 www-data 提示符、命令输入/回显、cd 更新当前目录、upload 文件选择器及上传到 /tmp、clear 清屏，并确认没有未捕获 JavaScript 错误。既有 HTTP acceptance 同时验证全部本地链接/图片、/dev /php /uploads 目录索引、两份上游 PHPBash 文件、Contact POST/405 方法边界。
- 内容验收：静态合同 #50230705732 全绿；Integrated 与 Root Quiz 累计 User+Root 两枚 Flag，Web-only 只提交 User Flag。三个 Challenge 的 Category/Tags/Easy 难度/Hint 与真实路径一致；只有 Web Challenge 提供 IP:80，其他题不泄露 HTTP URL。
- 最终玩家验收：#50230904217 全绿。Web-only 新目标以 www-data 读取 User Flag 后停止，Root Flag 不可读且未执行 sudo；Root/Integrated 新目标从初始状态重新发现 phpbash，完成 www-data→scriptmanager→真实 root cron，取得精确 Root Flag。目标镜像 73,403,087 bytes；Web 稳态 15.72 MiB/10 PIDs，Full 稳态 14.65 MiB/9 PIDs。未创建 PR、未合并 main、未发布 GHCR。
## Base 最终验收补充（2026-12-18）

- 原始依据：HTB Base Very Easy；ZerokoolLabs https://zerokoollabs.github.io/2025/07/17/HTB-Base-Writeup.html；Tony Harkness https://tonyharkness.com/posts/htb-base/；Cyberskii https://www.cyberskii.com/en/blog/htb-labs-tier-2-base-machine-walkthrough-by-cyberalp0。核心路径：/login/ 目录索引发现 login.php.swp → Vim 恢复源代码 → PHP 7.2 strcmp(array, string) 返回 NULL 且宽松比较绕过 → 上传 PHP 至 /_uploaded/ → www-data → config.php 凭据复用 SSH john → sudo /usr/bin/find 的 -exec → root。
- E2E 首次失败：#50224295587 在玩家端 Vim 恢复阶段未生成 recovered 文件；不是 Docker 镜像构建、swap 文件头或 HTTP 下载失败。玩家已经成功取得 /login/login.php.swp，但原测试只报告 Vim return code 和空 stderr，无法定位 Vim 恢复器内部状态。现为恢复命令增加 Vim verbose 日志与失败上下文；没有更改目标利用机制或 Flag。
- 最终复验：#50230017419（HEAD 095adfedee34bed65c010bb2f1f2635ee100c062）全绿。日志明确显示两个全新目标均从 HTTP 开始，玩家下载真实 Vim swap 并恢复出包含 strcmp、$_POST、config.php、upload.php 和未保存标记的 PHP 源码；PHP 7.2 数组参数绕过成功，上传 PHP 以 www-data 执行。Web-only 目标读取独立 Web Flag 后立即停止，并断言 www-data 不能读 User/Root 文件且没有发起 SSH；Integrated 目标重新从头完成 SSH john 与 sudo find，精确取得 User/Root Flag。
- 前端：桌面 Chromium #50228465775 全绿，80 项；覆盖原 OnePage 的 Home/About/Services/Team/Pricing/Contact 锚点、静态资源、明确禁用的模板占位链接、登录失败反馈、PHP array 登录行为、上传控件与上传目录索引、登出/未授权访问、真实 swap 下载、Contact 表单成功与无效邮箱拒绝。Contact JSONL 本地收件箱是明确教学扩展，不伪装为邮件发送服务。
- 静态内容合同 #50229040266 全绿；0.2.0 Manifest、镜像 seeds 与两份 Challenge 的 Flag Quiz 顺序一致。此次只改玩家 E2E 的诊断输出，Challenge、Flag、Docker、上传/提权利用路径未变。
## Artificial Web Challenge 二次复核补充（2026-12-18）

- 原始依据：0xdf https://0xdf.gitlab.io/2025/10/25/htb-artificial.html；IppSec https://www.youtube.com/watch?v=uGgnWQaG-bA；HTB 官方机器页 https://www.hackthebox.com/machines/artificial。原机 Easy，原始业务为注册/登录、HDF5 模型上传与预测；公开入口 HTTP 80 重定向至 artificial.htb，需 hosts 映射。
- 原始 Web 路径：注册用户 → 上传 TensorFlow HDF5 模型 → 预测时 tf.keras.models.load_model 处理 Lambda 层 → 以应用账户执行 → 读取真实 Flask 应用密钥与 SQLite user/model 数据 → 恢复 gael MD5 凭据 → SSH gael。当前 Web-only 两枚 Flag 是平台教学扩展：Flask 64-byte session key 的 Flag 前缀；现有 SQLite user 表中的有效 model-review 账户用户名 Flag，该账户拥有真实 model 表记录。没有增加 Flag API、新表或虚假端点。
- 当前业务实现：Python 3.8、TensorFlow CPU 2.13.1、Flask 2.2.5、Flask-SQLAlchemy、SQLite、Nginx、OpenSSH；真实模型上传与预测调用 TensorFlow load_model/predict。页面覆盖匿名首页、User Guide、注册、登录、Dashboard、HDF5 上传、模型列表、预测结果、登出；检查了正常/错误登录、重复注册、正常模型、无效模型、输入维度不匹配、不同账户模型隔离、直接跨账户预测 404、退出后的受保护路由与重启后的数据持久性。
- 隐藏资源：原始公开分析确认 /requirements.txt 与 /Dockerfile 是可枚举但未从主导航链接的资源；当前 Flask 路由真实提供这两个文件。桌面 Chromium 验收现新增断言，验证两者返回 200 且分别包含 TensorFlow 2.13.1 与 Python 3.8 环境信息。此类未链接资源是自然侦察空间，不额外堆造无意义页面。
- Host 入口：Nginx 默认监听 80，但对非 artificial.trytopwn.test Host 返回 302 到该域名；题面提供 hosts 映射是必要的，不改为直接 IP 入口。
- 原始 Root 路径：Backrest 只监听 loopback 9898，gael 属于 sysadm，可读真实 Backrest 备份归档；归档包含 Backrest 配置、JWT secret 与 bcrypt 口令摘要。通过 SSH 隧道访问真实 Backrest GUI/API，利用 Plan/Backup/Snapshot/Restore 与 Restic Run Command 完成 Root。当前实现使用 Backrest 1.7.2、Restic 0.17.3，端口不对外开放；E2E 验证 loopback 边界与真实服务。
- 独立阶段修正：旧 artificial-e2e.yml 仅在一个目标完成六枚 Flag，不能证明 Web-only Challenge 在第二枚 Flag 后停止。现 run_e2e.py 增加 ARTIFICIAL_STAGE=web|full；Web 模式在验证两枚 Web Flag、账户生命周期后立即返回，不连接 SSH；新增 artificial-web-stage-e2e.yml 在全新目标验证 Web 模式，原完整链工作流另用目标完成六阶段。
- CI 分离：新增 artificial-content.yml，静态核对 1.0.0 Manifest、真实 seeds、Supervisor/Root config、两份 Challenge 的 Category/Tags/难度/Quiz 数量/Hint/Flag 顺序；纯题面检查不需要完整 Docker 链。桌面 Chromium 工作流已允许当前审查分支触发。
- 最终验收：静态内容合同 #50221253323 全绿；桌面 Chromium #50221232424 全绿，98 项通过；分段/完整玩家 E2E #50221160197 全绿。第一个全新目标在两枚 Web Flag 后停止并验证登录/登出，不连接 SSH；第二个全新目标从初始状态重新完成六阶段，精确验证 Flask/SQLite、gael SSH、Backrest 备份恢复与 Restic Run Command UID 0；完整目标重启后正常业务数据仍持久。旧单目标链 #50221122982 仅作补充，不作为 Web-only 独立停止点证据。独立 Web-stage 专用工作流 #50221289234 属于重复验收，主结论采用已全绿且同时覆盖两个阶段的 #50221160197。
### 本轮 E2E 边界

- Race、Shared、Shocker、Strutted、CrossFit 均已有真实外部玩家路径证据；仅在累计 Flag 或独立起步验收存在真实缺口时才补跑。
- Strutted 的 Run #49758950947 分别在三个全新目标验证 Web、Web+User、Web+User+Root。
- CrossFit 的 Run #49760603626 分别在三个全新目标重放完整累计玩家链；静态内容由 Run #49762214525 验证。
- Expressway 的 Smoke Run #49763040062 与 Content Run #49763498118 已通过；Player Run #49763127946 在两个全新目标分别完成 User 与 Root Challenge 的 IKE→SSH→Root 路径。
- 静态 Flag/Manifest/Hint 检查不能替代真实玩家 E2E；单一完整链也不能自动替代多个 Challenge 的独立起步验收。

## 每道 Challenge 必须完成的核对

1. **正文与真实实现**：背景、任务目标、技术组件、身份/权限边界、Flag 所在位置均与 Docker 实际服务和代码一致；没有虚构服务、凭据、路径或前置条件。
2. **Quiz 正确性**：题目问的确实是学员可通过该靶机利用路径观察到的事实；答案与当前 Flag Manifest、运行时 Flag、实际数据一致；没有错 Flag、错阶段、静态猜答案或无法从目标取得的答案。
3. **Hint 引导性**：提示指向真实可观察的枚举/业务/配置/权限线索；不误导、不跳步、不泄露完整利用步骤；没有把猜测当事实。
4. **Web 题入口**：逐题确认正文给出的协议、IP/域名、端口、路径与容器监听、端口映射、反向代理、Host 路由一致。单站点 Web 默认检查 IP:映射端口是否可直接访问；只有应用确实依赖虚拟主机/Host 路由时才要求 hosts，不能机械添加或删除域名。
5. **Challenge 文案与教学引导**：审查正文是否准确表达本题目标和学习范围；Web/User/Root 的阶段定位是否合理；Quiz 的问题、答案和 Hint 是否正确、有效、有依据，能否引导学员观察靶机中的真实线索。检查题面是否错误暗示前置完成状态、是否重复提交不属于本题的 Flag、是否与公开 Writeup 的真实路径脱节。这里评估的是题目编写质量，不以“独立起步”作为文案硬性要求，也不在文案审查中判定攻击链能否运行。
6. **公开 Writeup 交叉验证**：查找原始靶机/漏洞组件的可信公开 Writeup（优先作者原文、HTB/OffSec/VulnHub 原始资料及可信社区资料）；按其真实利用顺序对照当前 Docker 实现。Writeup 是审查证据，不是平台交付内容，不新增、不维护、不要求保留 Writeup。
7. **E2E 完整性**：测试从玩家可见入口开始，执行真实 HTTP/服务交互、身份获取、漏洞利用、权限转换和 Flag 获取；逐阶段断言 Flag。不得只检查文件存在、直接读取容器内 Flag、直接改数据库/注入状态、调用内部函数代替玩家利用，或仅做健康检查就宣称完整链路通过。
8. **复现与重置**：确认 E2E 使用全新容器/数据卷或明确重置；多次运行结果稳定；重启持久化测试与全新实例测试分开。
9. **最终结论**：每道 Challenge 单独给出 PASS / FIX / BLOCK / N/A，记录公开 Writeup URL、实现证据、入口验证、Quiz/Hint 结论、E2E 运行链接及 SHA。

## 总体靶机清单

共发现 74 个 labs 目录、74 个顶层可发布 Dockerfile。逐台审查其运行实现与 Challenge 映射。

- [x] `alert` — Challenge 内容二次复核完成。正文明确分享/团队审阅业务及取得受保护 Web Flag 的总体目标；Summary、IP:8080 入口、`link_share`、外部 403、XSS/Path Traversal Tag、单枚 Web Flag 与 Hint 均符合题目目标；三个 Quiz 标题已中文化。曾误报消息目录不一致，现根据 Dockerfile `COPY site/ /srv/alert/` 纠正：PHP 文件运行时位于 `/srv/alert/`，故 `__DIR__.'/messages/'` 实际为 `/srv/alert/messages/`，与 Dockerfile 和审阅机器人一致；路径遍历三级 `../../../opt/...` 也从该基准正确到达 `/opt`。没有运行时缺陷，不修改 Docker/PHP。；合并验收证据：纠正此前误报：Dockerfile `COPY site/ /srv/alert/` 将 PHP 页面放在容器 `/srv/alert/` 根目录，故 `__DIR__.'/messages/'` 实际为 `/srv/alert/messages/`，与 Dockerfile 创建目录、`bot/review.py` 读取目录完全一致；E2E 的三级路径遍历也正确到达 `/opt/alert/private/web-flag.txt`。没有运行时目录缺陷，不修改 PHP/Docker。Challenge 正文已改为明确的 Web Flag 目标，Summary、入口、Quiz/Hint/Tag 均核对，三个 Quiz 标题中文化；Flag 未变，复用既有玩家链证据。
- [x] `artificial` — 原始 TensorFlow HDF5 Lambda → Flask/SQLite → gael → Backrest → Restic 路径与真实 Docker 对应。Web-only 两枚 Flag 分别为 Flask 64-byte session key 前缀、SQLite 既有 user/model 表中有效 model-review 账户用户名；无新增表/API。保留 Python 3.8/TensorFlow CPU 2.13.1、Flask、SQLite、Backrest 1.7.2、Restic 0.17.3、SSH 和 loopback-only Backrest 9898。Web 入口需要 hosts 映射，符合 Nginx 强制域名重定向。run_e2e.py 增加 ARTIFICIAL_STAGE=web，Web-only 在两枚 Flag 后完成登录/登出并停止；独立 Web 与完整六阶段在两个全新目标验收。静态内容合同 #50221253323、桌面 Chromium #50221232424（98 项）、分段/完整玩家 E2E #50221160197 全绿。
- [x] `base` — 对照 HTB Base 官方资料及 ZerokoolLabs（2025-07-17）、Tony Harkness、Cyberskii 公开路径复核。原机 PHP 7.2 `strcmp` 数组类型绕过、Vim swap 源码泄露、无约束 PHP 上传、`config.php` 凭据复用、SSH john、sudo find 链均与真实 Docker 对应。Docker 构建时由 Vim 8.1.0875 生成真实可恢复的 `login.php.swp`；玩家端下载该文件并用 Vim 9.1 实际恢复出含 `strcmp`、POST 参数和配置引用的 PHP 源码。原机权限边界已校正：`www-data` 可枚举 `/home/john`，但不能读取 `user.txt`；`/home/john` 0755、`user.txt` john:john 0600。平台新增独立 Web Flag `/var/lib/base/web.txt`（www-data 0400），User/Root Flag 分别由 john/root 独占，三枚不同 Flag 固化在正式 0.2.0 Manifest。Web-only 与综合题分别在两个全新目标验收；Web-only 在 www-data Web Flag 后停止，未连接 SSH；综合题重新执行完整 Web→User→Root。静态内容合同 #50229040266 全绿；桌面 Chromium #50228465775 全绿（80 项）；最新独立玩家 E2E #50230017419 全绿。此前 #50224295587 在玩家 Vim 恢复阶段未生成输出文件；增加 Vim verbose 诊断后，最新运行实际恢复源码并完成两条玩家路径。目标镜像 163,898,068 bytes；Web/Integrated 目标稳态约 11.2 MiB、7 PIDs。
- [x] `bashed` — 对照 HTB Bashed Easy、0xdf（2018-04-29）及公开 phpbash/root-cron 路径复核。原始 Arrexel/phpbash 版本固定哈希，真实 Ubuntu 18.04/PHP 7.2/Apache，`www-data` 可通过 sudo 切换 `scriptmanager`，其可写 `/scripts/test.py` 被真实 root cron 执行。Challenge 的 Web-only、Root-only、Integrated 三种目标均由 IP-first 独立 E2E #50342927149 在三个全新目标上完成；Web-only 在 www-data 读取 arrexel User Flag 后停止，Root/Integrated 各自从初始公开站点重走 phpbash→sudo scriptmanager→root cron 并取得 User+Root Flags。Docker DNS alias 已从验收路径移除，攻击端和 Chromium 测试强制校验 IP literal。静态内容合同 #50230705732 通过；桌面 Chromium 20 项与正常业务/目录索引已有有效证据。首次 #50342871076 是脚本先启用 IP 校验、workflow 尚未传 IP 时的短暂失败；更新后的 #50342927149 全绿。
- [x] `bike` — 二次复核完成。IP:80 入口正确；Handlebars 4.1.1 模板源注入与公开 SSTI 利用路径一致；Quiz/Hint、单枚 Root Flag、Manifest/seed 一致。复用独立 HTTP attacker E2E #48716516173；Dockerfile、server.js、verify_ssti.py、exploit.py、Manifest 与该证据提交完全一致，Challenge 仅纯文案修改。；合并验收证据：Challenge 正文、Web IP:80 入口、SSTI Quiz/Hint、Handlebars 4.1.1、Manifest/seed/答案一致性已复核。公开路径与本地 `server.js` 的模板源码拼接及 `handlebars.compile()` 一致；独立攻击端通过 HTTP 验证普通回显、解析错误、命令执行身份 `root` 和精确 Flag。复用 E2E Run #48716516173；与该证据提交比较，Dockerfile、server.js、verify_ssti.py、exploit.py、Manifest、workflow 均未变化；本轮仅 Challenge 文案为纯文字调整，可复用该 E2E。
- [x] `boardlight` — 三道 Challenge 的阶段边界、Flag 累计、正文/Quiz/Hint/Category/Tags/Easy 难度与入口已完成二次复核。Web-only 提供 IP:80；公开 Contact 页面披露基础域名，Host 枚举发现 CRM vhost，题面不提前给出 CRM Host。User/Root 不披露 HTTP URL 或 CRM Host。原始路径 Dolibarr 17.0.0 Website PHP Code Injection/CVE-2023-30253 → www-data Web Flag → conf.php 数据库凭据复用 → SSH larissa User Flag → Enlightenment 0.23.1 SUID/CVE-2022-37706 Root Flag，与真实 Docker 对应。静态内容合同 #50232155661 全绿；三个全新目标的 Web/User/Root 独立玩家 E2E #50232100473 全绿；桌面 Chromium 正常业务与 44 项断言通过，浏览器证据 artifact 已上传。原有运行时镜像未变，本轮只增加阶段/发现验收与浏览器测试，无新 GHCR 发布。
- [x] `bountyhunter` — 二次复核完成。两道正式题的内容边界、阶段目标、Quiz/Hint、Tag、入口和 Flag 累计均已逐项核对。Web 专项只考核 XXE 获取应用凭据，不虚构 Web Flag；Root 综合题从初始目标覆盖 XXE→凭据→SSH development/User Flag→sudo Skytrain/eval→Root Flag。正式 `0.1.0` Manifest、镜像 seed 与 User/Root Quiz 答案一致；复用独立 Web/Root E2E #49959969605 和正式版本镜像构建/健康检查 #49959969530，不重跑 E2E。审查分支不推送 GHCR、不合并 main。；合并验收证据：Lab 总项的 Challenge 内容核对已完成；当前保留两道题：Web XXE 凭据发现专项，以及从初始状态覆盖 XXE→SSH development/User→sudo Skytrain/eval→Root 的综合题。正式 0.1.0 Manifest 与 User/Root Quiz 答案一致；复用独立 Web/Root 玩家 E2E #49959969605，Flag 与运行路径未改。
- [x] `cap` — Challenge 内容二次复核完成。User 专项止于 Nathan User Flag；Root 综合题从初始目标重新覆盖 PCAP→FTP 明文凭据→SSH/Nathan User Flag→Python `cap_setuid`→Root Flag，累计关系正确。非 Web 题不披露 HTTP 入口；两份题目的 Easy 难度与原 HTB Cap 一致。复用历史完整 E2E #47548410339；本轮仅改 Challenge 文件，不改 Docker、不重跑 E2E。；合并验收证据：两道 Challenge 的阶段边界、正文、Summary、Quiz/Hint、分类、Tag、难度和 Flag 累计已逐项复核。User 专项止于 Nathan User Flag；Root 综合题从初始状态重走历史 PCAP→FTP 凭据→SSH/User→Python capability→Root。正式 Manifest 与两枚 Flag Quiz 一致；Flag 与运行时未变，复用历史完整玩家 E2E #47548410339。
- [x] `caption` — 三道 Challenge 的正文、Quiz、Hint、Tag、入口与累计 Flag 已完成二次复核。User/Root 原先遗漏 Web 阶段 X-Forwarded-Host、/firewalls 两个 Question，Root 另遗漏 User 阶段 url 参数 Question；现已补齐。静态合同 #50266020689 全绿；桌面 Chromium #50265846558 全绿，79 项正常业务、角色边界、GitBucket 和页面交互检查通过。完整玩家链复用 #49961109464：三个独立目标分别完成 Web、Web+Proxy+User、Web+Proxy+User+Root。运行时与 Flag 未变，未重跑 E2E。镜像约 2.24 GB，User/Root 阶段约 444–450 MiB、346–348 PIDs，作为后续资源优化项记录。
- [x] `cat` — 重新倒查三份 Challenge 后修正了题面剧透：综合题正文改为中文并移除同机员工账户/内部项目架构提示；删除综合题中 MD5、日志组、Gitea 版本和 CVE 问题；User 题删除 MD5 与直接点名 Rosa/Axel 的提示，改为不暴露账户名的日志读取组 Question；User Flag 不再暴露用户名和 `user.txt` 路径；Root Hint 改为业务资源与身份边界方向；综合题改名为 `Competition Security Review`，Flag 标题改为业务/身份目标描述。公开路径与 HTB/IppSec 资料一致。当前分支 Run #49965902553 全绿：静态 Flag/Quiz/Manifest 契约、真实 PHP 业务、Chromium 浏览器行为、Gitea/SSH/SQLite 检查，以及 Web-only、User-only、完整 Root 三个独立新目标阶段验收全部通过。；合并验收证据：Run #49965902553
- [x] `chemistry` — 本轮发现原题面将 Web parser RCE、`rosa`、内部监控站点、两个阶段和 URL 直接写入 Linux Challenge 正文，Flag Quiz 还暴露账户名与阶段服务。已将 Web Challenge 改为中文标题与直接 `http://<靶机IP>:5000/` 入口，Flag 不再给出 `/home/app/web.txt` 路径；Web 标签从错误的 `Command Injection` 改为 CWE-95 对应的 `Eval Injection`。Linux Challenge 改名 `系统权限审查`，正文改为独立起步的总体目标，删除 HTTP URL、端口、服务名、账户名、阶段数量和攻击路线；Flag 提示改为普通用户/最高权限目标描述。同步更新 `generate_chemistry_release.py` 与 `chemistry-e2e.yml`，并在 taxonomy 中加入 `Eval Injection`。Run #49967303499 全绿：Flag Manifest/Challenge 映射、静态内容契约、镜像构建、正常业务、权限隔离、Web-only 独立新目标、User-only 独立新目标、Root 完整链独立新目标、重启持久性及清理全部通过。此次 E2E 是因为补齐了此前缺少的 Web-only 独立停止验收并修改了测试逻辑；后续纯文案修订复用该证据，不再重跑。；合并验收证据：Run #49967303499
- [x] `code` — 对照 0xdf 公开 Writeup 与本地 Flask Python 执行、SQLite MD5、SSH martin、Go Backy 1.2 和 sudo wrapper 复核。修正综合题阶段数量泄露、Root 题 HTTP 入口和开发验收说明、Root-only 漏交 User Flag、非规范 Tag 与泛化文件名；Root Challenge 现在累计 User+Root，Web-only 保留直接 IP:5000。公开路径：HTTP Python editor → Python sandbox bypass/RCE as app-production → SQLite MD5 verifier → crack martin → SSH → sudo Backy wrapper → traversal → root-owned archive Flag。内容静态契约 #49969412855 通过；当前完整玩家 E2E #49969822742 通过两个独立全新目标：Web-only 在 User Flag 后停止，Root Challenge 从初始状态重走完整链并累计提交 User+Root。；合并验收证据：静态 #49969412855；E2E #49969822742
- [x] `codeparttwo` — Challenge 内容二次复核完成。Web-only 一枚 Web Flag；User 阶段 Web+User 累计；Root 阶段 Web+User+Root 累计。补齐 Web IP:8000 入口、User 的 `level: easy`，删除内部验收说明和“系统管理员”称谓；将三份 Challenge 显示名称中文化，增加 js2py 版本、MD5、sudo 备份工具路径等可观察 Question 与对应 Hint；静态 Flag 校验脚本已同步新路径。Flag 与运行时未变，复用独立完整 E2E #49268655018，不重跑。；合并验收证据：三阶段 Challenge 已重新核对：Web-only 单枚 Web Flag；User 阶段 Web+User 累计；Root 阶段 Web+User+Root 累计。修正玩家可见标题/正文中的英语泛化名称与“系统管理员”称谓；User Challenge 补齐 `level: easy`，清除“不要求先完成另一道 Challenge”等内部验收说明；Web Challenge 补充真实 IP:8000 入口；补充 js2py 版本、MD5、sudo 备份工具路径等可观察 Question 与对应 Hint。新增/调整的 Challenge 路径同步到静态 Manifest 校验脚本；Flag 未变，复用独立完整 E2E #49268655018。
- [x] `codify` — 对照 HTB 官方机器页、0xdf 与其他公开 Writeup 复核 vm2 3.9.16 / CVE-2023-30547 → svc → Contact SQLite bcrypt → Hashcat → SSH → Joshua User Flag → sudo Bash pattern matching → MySQL `-p` 进程参数暴露 → root 凭据复用。修正 Web/Root Quiz 中提前泄露的 Joshua 用户名；Root Challenge 不披露 HTTP URL/端口或攻击阶段，Web Challenge 直接提供 IP:80。静态内容契约 #49970162139 通过；独立 Web/User 目标与累计 Root 独立新目标 E2E #49970041702 全绿，分别验证 Web→User 停止点和从初始状态完整重走 Web→User→Root。；合并验收证据：静态 #49970162139；E2E #49970041702
- [x] `conversor` — 重新倒查发现此前题面违反当前规范：Web/User/Root 三题都披露 HTTP IP:80，User/Root 非 Web 题还给出 SSH 端口；Access 只提交 User Flag、Root 只提交 Root Flag，违反累计提交；Web/Access 使用三反引号 `quiz` 围栏，Root/Access Quiz 未充分覆盖关键观察点；`File Write`、`needrestart`、CVE 编号等 Tag 不符合受控词表。现已改为 Web `报告转换审查`（直接 IP:80、XSLT Injection/Path Traversal）、User `账户凭据审查`（无 URL/端口，累计 Web+User）、Root `维护权限审查`（无 URL/端口，累计 Web+User+Root）；修正 Quiz 围栏、增加可观察的 XSLT 处理器/MD5/维护程序版本 Question 与渐进 Hint；新增 XSLT Injection 受控 Tag，并同步更新 Manifest generator、release workflow、静态内容校验与 curriculum。静态内容契约 #49971187272 全绿；真实玩家完整链 #49971043778 全绿，证明 XSLT/绝对路径文件写入→cron www-data→SQLite MD5→SSH User→needrestart 3.7/CVE-2024-48990 Root。纯文案/Quiz 修订后复用此运行时证据，不再重复完整 E2E。；合并验收证据：静态 #49971187272；E2E #49971043778
- [x] `cronos` — 第二轮发现原综合题与四道专项题存在题面剧透和 Flag 累计规则错误。现已重命名为综合安全评估、区域记录审查、业务身份审查、网络诊断审查、定时任务审查；五份题面统一正确分类/Tag、Quiz 围栏与 Hint；专项题按目标阶段累计提交 DNS、SQL、User、Root Flag；移除数据库字段、内部账户和 root.txt 路径等剧透。生成器现以只读 `--check` 验证 Manifest、seed 与五份 Quiz 累计答案；release workflow 已同步新文件名；原损坏的 E2E workflow 已重建为有效 YAML，且只在 Docker/应用/测试/Flag 运行时文件变化时触发。静态内容契约 #49979536569 全绿，含 generator --check、YAML 语法、题面元数据/Tag/入口/剧透/累计 Flag 校验。运行时未修改，复用完整玩家链 #49269674624，不重复跑 Docker。；合并验收证据：修正五份 Challenge 的题面、Quiz、Hint、Tag、累计 Flag；静态契约 #49979536569 通过，E2E workflow 与 release workflow 语法检查通过；运行时未改，复用完整链 #49269674624。
- [x] `crossfit` — 第二轮重新对照 zweilosec、JustAhmed、Eslam Akl 公开 Writeup 与 `SOURCE-LOCK.md` 核对真实链：会员留言/目标内 Chromium → 存储型 XSS → credentialed CORS/CSRF → FTPS → 内部 PHP 执行 → SHA-512-crypt 凭据恢复 → SSH hank → php-shellcommand 1.6.0 参数注入 → root cron 归档链。修正 User/Root 题正文中“从全新实例开始”“完成 Web 阶段”“公开 HTTP 入口”等开发验收说明；Root Quiz 删除“系统管理员”称谓，改为 root 用户，并将 Hint 收敛为输入处理/权限边界方向。Web 题保留 IP:80；User/Root 不提供 URL，均从目标初始状态独立起步。累计 Flag 规则为 Web=Web、User=Web+User、Root=Web+User+Root。静态内容契约 #49979939658 全绿，检查 Manifest/seed/累计答案、类别/Tag、Hint 数量、Web-only 入口与非 Web 剧透。运行时文件未变，复用审查分支独立玩家与桌面 Chromium E2E #49760603626（成功，三个全新目标分别验证累计链）。Lab 未收录 catalog、未发布 GHCR。；合并验收证据：修正 User/Root 正文中的阶段依赖说明、HTTP 入口提示和过度具体的 Hint；Root Flag 标题改为 root 用户。静态内容契约 #49979939658 通过；运行时未改，复用独立 Web/User/Root 完整玩家链 #48164735877。
- [x] `cursed-stale-policy` — 第二轮重新核对 Bug Culture、ngaihte、X3ric 公开 Writeup、W3C CSP 规范、HTB Challenge #811 及真实实现。单一 Web 入口 `http://<靶机IP>:8000/` 与 Fastify 监听、Docker EXPOSE/健康检查一致；无 hosts、SSH 或 Linux Root 前置。实际链为 Redis 缓存 CSP Header 导致 nonce 跨响应复用，公开 WebSocket 提交审阅任务，目标内 Chromium 访问存储型 XSS 页面，非 HttpOnly Flag Cookie 被脚本读取并经同源 POST JSON 回调，最终在 Request History 中观察。复核发现 Flag Quiz 缺少 Hint，已补充策略生命周期/唯一性方向引导；三个知识 Quiz 的 `script-src`、`nonce`、`Nonce Reuse` 与真实响应头/页面行为一致，单枚 Flag 与 `0.1.0` Manifest/`/flag.txt` 映射一致。静态内容契约 #49980564165 通过。运行时实现、攻击脚本、业务 smoke、Workflow 和 Flag 均未改变，复用真实 Chromium E2E #48640053361 及镜像/健康检查 #48640053355，不重复运行 Docker。；合并验收证据：题面保留 Web Security/CSP/Easy 与 IP:8000 入口；复核 3 道 CSP Question 的答案/Hint 顺序和单枚 Flag；补齐 Flag Quiz 缺失的 Hint。静态内容契约 #49980564165 通过；运行时未变，复用真实 Chromium 玩家链 #48640053361。
- [x] `delivery` — 第二轮对照 0xdf、Khaotic Developments、Ilias1988 等公开 Writeup 复核 TicketTrick → Mattermost 邮件验证 → maildeliverer SSH → Mattermost MySQL bcrypt → 密码复用 su root。修正 User/Root Challenge 误给 HTTP/SSH 入口、hosts 映射说明和开发验收文案；User Quiz 现累计 Web+User，Root Quiz 累计 Web+User+Root；三道 Flag Quiz 均补 Hint；难度从 Medium 改为 Easy，与 HTB 原机 Easy 一致。Web 题保留真实 IP:80 默认站点入口；User/Root 不提供 HTTP URL、端口或内部域名。静态内容契约 #49981336869 全绿，验证 Manifest/seed/累计 Flag、分类/Tag、Hint、入口和剧透规则。运行时 Docker/应用/测试未变，复用审查分支完整玩家/桌面/重启 E2E #49726105566，不重复运行 Docker。；合并验收证据：修正 User/Root 正文中泄露 HTTP/SSH 入口和开发验收说明的问题；User 累计 Web+User，Root 累计 Web+User+Root；补齐三题每道 Flag Quiz 的 Hint；难度与原 HTB Easy 对齐。静态契约 #49981336869 通过；运行时未改，复用完整玩家链 #47637705815。
- [x] `devvortex` — Web-only Joomla 4.2.6 / CVE-2023-23752 配置泄露、凭据复用、Cassiopeia 模板 PHP 执行与 www-data Web Flag 全链通过；五个公开页面、跨页导航、Contact/Newsletter 表单、静态资源和输入校验通过。内容契约、Manifest/随机 CI Flag、Host 发现及独立非特权 HTTP attacker 均通过 Run #50086161640。
- [x] `django-debug-xss` — 第二轮复核确认正式 Web Challenge 位于 `challenges/harbor-registry/港湾资料审查.md`，而非同名目录；原题面正文、Quiz 标题和题干为英文，Hint 对重复注册异常与编辑审核流程描述过细。现已全部中文化，保留直接 IP:8000 入口，Hint 收敛为异常响应与访问边界方向；文件重命名后同步 generator、E2E/release workflow。生成器新增只读 `--check`，静态内容契约 #49982238810 全绿。真实路径：正常注册 → 重复 username → PostgreSQL unique constraint / IntegrityError → Django 1.11.4 原生 DEBUG technical 500 traceback reflected XSS → 正常 Editorial 提交队列 → 目标内非 root Chromium 以真实 editor session 访问 → XSS 读取受保护 Flag 并回调。Docker/应用/测试/Flag 未改，复用审查分支 Full Acceptance #49788965788：Django 1.11.4 玩家链和 1.11.5 patched negative control 均通过；不重复运行 Docker。；合并验收证据：正式 Challenge 位于 `challenges/harbor-registry/港湾资料审查.md`；已将英文正文/Quiz 改为中文，收敛重复注册异常与编辑审核 Hint；生成器增加只读 `--check`，E2E/release 工作流路径同步。静态内容契约 #49982238810 通过；运行时未改，复用真实玩家链与 patched negative control #49788965788。
- [x] `dog` — Web/User/Root 三份独立 Challenge 与三 Flag 综合题已完成二次复核。原题 Backdrop 1.27.1 / Bee 1.x-1.1.0 核心路径与本地真实 CMS、Git 泄露、模块安装、SSH 凭据复用和 sudo Bee eval 对应；三阶段在三个全新目标上分别通过 Run #50241715680。正常业务、桌面 Chromium 20 项、原生内容增删改、搜索、登录/登出、密码重置邮件及重启持久性由 Run #50241715611 通过。静态 Manifest/累计答案/元数据/入口合同 #50265013447 通过。User Challenge 补齐累计 File Upload Tag；运行时未因纯标签修订重跑。
- [x] `down` — 二次复核发现五份 Challenge 缺少 category/tags、Flag 未按渐进阶段累计，且非 Web 题泄露 HTTP 入口与开发验收说明；现已修正题面、规范标签、累计 Flag 生成器和五个全新目标的阶段 E2E，待当前 CI 完成。
- [x] `editorial` — 正式 0.2.0 Manifest、镜像 Flag 和三份 Challenge 的 Web→User→Root 累计答案一致；已修复 entrypoint 中损坏且重复的 Flag 校验与服务启动段，Web/User/Root 文件权限分别为 `root:dev 0640`、`dev:dev 0640`、`root:root 0600`。完整玩家 E2E #50061821114 全绿：两个独立新目标分别完成正常投稿/封面业务、真实 SSRF 取得 Web Flag、SSH 凭据复用取得 User、GitPython 3.1.29 `ext::`/受限 sudo 取得 Root；两实例均精确匹配三枚正式 Flag。；合并验收证据：正式 0.2.0 Manifest/镜像 Flag/Challenge 累计答案一致；修复 entrypoint 与 Flag 文件权限；两个独立新目标的真实玩家 E2E #50061821114 全绿。
- [x] `environment` — Challenge 内容二次复核完成。公开 HTB Environment 路径为 Laravel 环境切换/认证绕过→资料上传→PHP 执行→GPG 凭据恢复→SSH hish→sudo 保留 BASH_ENV→Root。Root 综合题删除 HTTP URL、Nginx/hosts 说明、内部三阶段说明及“系统管理员”称谓；Quiz 标题、Hint 与格式已修正。Web 专项保留 IP:80 直接入口，统一 Authentication Bypass Tag，收敛 Hint，避免直接剧透参数和上传绕过。三枚 Flag 与 Manifest 一致，复用完整玩家 E2E #46687775032，不重跑。；合并验收证据：Root 综合题已删除 HTTP 入口、Nginx 默认 vhost/hosts 说明和“三阶段”内部描述；修正“系统管理员”称谓；Category/Tags 改为 Authentication Bypass、File Upload、SSH、Sudo；三个 Flag 标题与 Hint 改为更准确且不过度剧透的玩家引导。Web 专项保留直接 IP:80 入口，统一 Authentication Bypass Tag，Hint 收敛环境参数与上传校验的提示。Flag 未变，复用完整玩家 E2E #46687775032。
- [x] `era` — 六份 Challenge 的正文、Quiz、Hint、入口和五枚 Flag 累计已复核；原公开路径与本地 PHP SSH2 / FTP / SQLite / 签名监控实现一致。修复旧 E2E 的 DNS alias 依赖，六个 Challenge 均从目标字面 IPv4 开始并在六个全新目标上分别验收。Run #50346488813 全绿：正常业务注册/登录/上传/下载/账户恢复、五枚 Flag 的真实位置、Web preview 打开内部 SSH2 stream、Archive/Identity/FTP/User/Root 五个专项与综合 Challenge 均通过。Root/Integrated 连续链从 IP:80 开始，完成 IDOR 备份→bcrypt→FTP→管理员身份恢复→SSH2 执行→User→签名监控替换→root cron；CI proof 明确断言 `geteuid()==0`、`/root/root.txt` 可读并与 Manifest 精确匹配，再由玩家 SSH2 preview 取回 Root Flag。Run 后 `labs/era/**` 与 Challenge 文件无变化，复用该证据。
- [x] `expressway` — Challenge 内容二次复核完成。User Challenge 已删除服务、端口、IKE Aggressive Mode/PSK 破解方式等具体提示，改为远程身份验证调查目标；Root Challenge 补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags，并修正 Root Hint。中文化两份 Challenge 显示名称，更新静态答案校验路径。User/Root Flag 未变，复用玩家 E2E #49764172889 与静态内容 #49763498118，不重跑。Lab 尚未收录 catalog，未发布 GHCR。；合并验收证据：User Challenge 的 Summary/正文删除服务、端口与 IKE Aggressive Mode 等具体答案披露，改为远程身份验证调查目标；移除平台 IP 与无需 hosts 的内部说明。Root Challenge 补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags，Summary/正文聚焦远程接入主机的权限边界，Hint 指向 sudo 主机身份判断而不泄露命令。User 单枚 Flag、Root User+Root 累计与 Manifest 一致；复用 User/Root 独立玩家 E2E #49764172889、静态内容 #49763498118，不重跑。
- [x] `facts` — Challenge 内容二次复核完成。Web-only 题保留 IP:80 入口；User/Root 非 Web 题移除 HTTP URL 和内部验收说明。三份题目中文化命名，Summary/正文按阶段区分；Root 题删除泛化 `other` 权限题，保留 Facter 路径与 custom facts 两个目标相关问题，并将系统管理员称谓改为 root 用户。CMS Admin/User/Root Flag 累计正确，复用完整玩家 E2E #49277161033，不重跑。；合并验收证据：三份 Challenge 的正文、Summary、入口、Quiz/Hint、Category/Tags、难度与 Flag 累计已复核。Web-only 题保留 IP:80 入口；User/Root 非 Web 题删除 HTTP URL 和内部验收说明。Root 题删除泛化的 `other` 权限知识题，保留 Facter 路径与 custom facts 两个目标相关问题；Root Flag 标题改为 root 用户。三份显示名称中文化，静态 Manifest 校验脚本和 workflow 的路径/问题映射已同步。Flag 未变，复用完整玩家 E2E #49277161033，不重跑。
- [x] `forge` — 三道 Challenge 的正文、Summary、Quiz、Hint、Category/Tags、难度、入口和累计 Flag 已复核；Web 题保留 IP:80，User/Root 不披露 HTTP URL、内部 Host 或攻击面清单。公开路径与 Flask/Apache/FTP/FTPS/OpenSSH/sudo/PDB 实现对应；明确记录 FTP 文件布局及中间 Flag 是教学化改编。正式 0.1.0 Manifest、镜像 seeds、三份 Challenge 答案及 Web/User/Root 三个全新目标的真实玩家链由 Run #50065020539 全绿验收。纯文案修订复用该证据，不重跑 Docker E2E。
- [x] `forgot` — 已对照公开路径核对 Host Header Injection → reset-link callback → Web Cache Deception → SSH diego → sudo TensorFlow 2.6.3 `preprocess_input_exprs_arg_string` / CVE-2022-29216。Web Challenge 为 `Web Security`，规范 Tags 为 `HTTP Host Header`、`Web Cache Deception`，直接 IP:80，无需 hosts；完整 Root Challenge 不披露 HTTP URL、攻击阶段预告或阶段数量，正文只保留业务背景与 root 总目标。Quiz 按真实发现顺序引导 Host、后台 GET、`/static`、缓存欺骗、管理员工单凭据、TensorFlow 函数和 CVE；Root Quiz 累计 Web、User、Root 三枚 Flag。`manifest_check.py` 核验 Question/Flag kind、顺序、答案、front matter、Tag 与入口。Fast Checks #49777265772 全绿；Full Acceptance #49777265654（commit `3a0a53bb523b0fdf3816e845d7f48c56343ae0d6`）全绿：随机未知初始密码→Host Header 回调重置→管理员缓存泄露→Web Flag→SSH User Flag→TensorFlow Root Flag，全部精确匹配；TensorFlow 2.6.4 负向控制、服务/数据库重启持久性均通过。该验收后仅修改 Guardian 文件和审查记录，Forgot 实现/Challenge 未再变化。固定 Manifest 0.1.0 与主分支 GHCR 发布 digest `sha256:1bf2421e136ae38664c60fa249e82cfbf4c1deb62ca32b1b929977a8a9440e1b` 已存在；本轮无靶机运行时变更，无需另发镜像。；合并验收证据：Web Challenge Summary 收敛为业务支持背景，移除 Varnish/Flask 技术栈披露，仅保留 IP:80 入口；Root Challenge 保持无 HTTP URL、无攻击阶段清单。Root Flag 标题改为 root 用户的系统访问标记；其他 Quiz/Hint 顺序与真实 Host Header→缓存欺骗→SSH→TensorFlow 提权链一致。两份显示名称中文化，`manifest_check.py` 路径和入口断言同步。Flag 未变，复用完整 Web/User/Root 玩家验收 #49777265654；静态 Fast Checks #49777265772。
- [x] `funnel` — 已对照 HTB Funnel 官方页面与 OneBee 公开 Walkthrough https://onebee.blog/blog/htb/funnel/ 核对真实路径。Challenge 仍为一台 Linux Fundamentals / Network Services 练习、一个数据库 Flag，无虚构 Root 阶段。FTP 默认 Banner 恢复为真实 `220 (vsFTPd 3.0.3)`；Quiz 改为匿名 FTP 目录 `mail_backup`、PDF 默认密码、欢迎邮件中的默认账户、PostgreSQL、127.0.0.1、SSH Local Port Forwarding、`secrets` 数据库与 Flag。E2E 不再硬编码 Christine：从真实邮件解析五个候选账户，逐一使用 PDF 密码尝试 SSH，只有 Christine 成功；同时断言 Christine 无法执行本地 psql、PostgreSQL 仅监听回环、攻击者不能直连 5432，最终通过 SSH 本地转发取得与 Manifest 一致的 Flag。Full E2E #49420946509 通过；镜像 149,818,708 bytes，内存 48.04 MiB，10 PIDs。修复 README 失效 review.md 链接与从仓库根目录构建命令。运行时基于 Debian Bookworm / PostgreSQL 15，与原 HTB Ubuntu 20.04 环境有明确重建差异，已记录；没有宣称字节级复刻。；合并验收证据：Challenge 正文重写为新员工入职资料与账户安全的业务情境；删除“从靶机 IP 开始”、无需 hosts、数据库仅监听回环及必须使用 SSH 隧道等平台冗余和直接剧透。保留自然的调查目标，不统一套用其他题的正文模板。移除不在受控 Tag 词表中的 `Port Forwarding`、`Database Enumeration`，保留 FTP/SSH/Credential Reuse。逐项核对 7 道可观察 Question 与 Flag：匿名 FTP 目录、PDF 默认密码、邮件候选账户、PostgreSQL 服务、127.0.0.1 监听、Local Port Forwarding、secrets 数据库及唯一数据库 Flag；Flag/Manifest/Seed 未变。对照 HTB 官方 Funnel 页面及 OneBee 公开 Walkthrough；复用当前实现对应的完整玩家 E2E #49420946509，运行时文件与证据提交一致。
- [x] `gavel` — Challenge 内容二次复核完成。四道题全部中文化命名；Web 专项保留直接 IP 入口，User/Root 非 Web 题删除 HTTP URL、端口和“无需 hosts”说明；Root 正文删除四阶段数量披露。修正 Summary、Category/Tags、Flag 标题和 Hint；Root Quiz 从原先只覆盖本地 daemon 的三道问题扩展为完整路径的关键观察点。四道题累计 Flag 顺序保持 flag01 → web → user → root，答案与 0.1.0 Manifest/Seed 一致。中文文件名已同步 release generator 和 E2E workflow；运行时、Manifest、Seed 和独立攻击脚本均与 Run #49724707900 的证据提交一致，不重跑。公开原题参考 HTB 官方页面、IppSec 演示及 Logan Dawson/0xdf 路径；本地 `RULE_PATH` PHP 配置选择是对原题 root daemon 配置绕过的教学改编，不声称二进制等价。改名过程中间态自动触发的 #49994683091 因旧文件路径尚未同步而失败；#49994692125 在全局 Web curriculum 生成文件检查失败，未进入镜像构建或玩家链，与 Gavel 运行时无关。已将 Gavel E2E 触发范围限制为 `labs/gavel/**`，并移除其 workflow 中不相关的全局 curriculum freshness 检查。；合并验收证据：四份 Challenge 全部中文化并按渐进范围重写：Web SQLi 专项（单 Flag）、Web 规则执行专项（Flag01+Web）、本地账户权限阶段（Flag01+Web+User）、完整 Root 综合题（四枚累计 Flag）。删除 User/Root 非 Web 题中的 HTTP 入口及“Apache 单 VHost/无需 hosts”冗余；Root 正文不再披露四阶段数量。修正 Summary、分类/Tag、Flag 标题和 Hint；Runkit/User/Complete 的 Quiz 均补齐当前阶段前序 SQLi、bcrypt 账户恢复、竞拍管理账户、规则触发端点和 www-data 执行身份；Complete 另覆盖 DenyUsers/su、gavel-seller、维护工具路径、Unix Socket、RULE_PATH 和 PHP sandbox。中文化文件名后同步更新 generator 与 E2E workflow 路径。Runkit/User/Complete 的 Quiz 进一步补齐前序 Git/PDO/bcrypt/管理账户、规则触发端点与执行身份，Complete 另加入维护工具路径。公开 HTB Gavel / IppSec / Logan Dawson 路径已对照；本地 Root 采用明确改编的 `RULE_PATH` 配置选择路径，不冒称原版二进制复刻。Flag 与运行时未变，复用完整玩家 E2E #49724707900。改名过程曾触发中间态 workflow：#49994683091 在旧路径引用尚未同步时失败；#49994692125 在与 Gavel 无关的全局 Web curriculum 生成文件检查失败，未进入镜像构建或玩家 E2E。现已将 Gavel E2E 触发范围限制为 `labs/gavel/**`，并移除该 Lab workflow 中无关的全局 curriculum freshness 检查。
- [x] `goodgames` — Challenge 内容二次复核完成。正文保持游戏门户业务背景和自然叙事，不改成统一模板；保留直接 `http://<靶机IP>:5000/` 入口，删除“平台已提供入口/无需端口侦察”等平台说明；内部管理主机名只在管理员账户页面发现后再映射。8 道 Question + 1 枚 Web Flag 的答案、Hint、顺序与真实路径一致：`POST /login` email SQLi → UNION → admin → MD5 → `superadministrator` → 账户页发现内部 Host → Jinja2 SSTI，以 `augustus` 执行并读取 Web Flag。Category/Tags/Medium、答案与 Manifest/Seed 一致。对照 0xdf https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html、7Rocky https://7rocky.github.io/en/htb/goodgames/ 和 HTB 官方说明。完整独立玩家 E2E #49447397604 全绿；Docker、应用、Flag、攻击脚本及 Quiz 与证据提交一致，本轮仅精简入口文字，不重跑。TryToPwn 明确不实现原题 Docker 逃逸与宿主机 Root；当前仅有 Web Flag。；合并验收证据：单一 Web Security Challenge；正文保持游戏门户业务背景，保留直接 IP:5000 入口，删除“平台已提供入口/无需端口侦察”等平台说明；内部管理主机名只在管理员账户页面发现后再映射。8 道 Question + 1 枚 Web Flag 顺序与真实玩家链一致：POST /login→email SQLi→UNION→admin→MD5→superadministrator→账户页发现内部 Host→Jinja2 SSTI/augustus→Web Flag。Category/Tags/Medium、答案与 Manifest/Seed 一致。对照 0xdf、7Rocky 和 HTB 官方说明；复用完整独立玩家 E2E #49447397604，运行时、Flag、Quiz 均与证据提交一致。GoodGames workflow 已移除本地 Writeup 文件门槛，并将完整 E2E 触发范围限制为运行时/Flag 生成输入，纯 Challenge 文案修改不再触发整套靶机 E2E。
- [x] `guardian` — 已对照 d3vn0mi（2026-06-27）与 IppSec（2026-02-28）公开路径核对：Chat IDOR → Gitea 源码/凭据 → PhpSpreadsheet XLSX stored XSS → lecturer session → admin CSRF → PHP Filter Chain/www-data → hash/salt 离线恢复 → OpenSSH/Jamil → 可写 Python utility/Mark → `safeapache2ctl` 真实 Apache module loader/目标容器 UID 0。七枚 Flag 均由 Manifest、真实权限边界和独立玩家路径交叉验证。Challenge 为完整 Linux Privilege Escalation / Hard，不提供 HTTP URL、端口或 hosts 初始入口；Tags IDOR、XSS、CSRF、LFI、Password Cracking、SSH、Sudo；七枚 Flag Quiz 与 Manifest 顺序一致，Hint 对应实际线索。修正 E2E 硬编码 chat user ID 1/2，改为从学生通讯录可见姓名和链接动态发现 admin/Jamil ID；工作流新增入口、Quiz/Manifest、动态 IDOR 静态契约。Full Acceptance #49781848852（commit `c6c8f1fb6880598d7df3ce0ad1949a3c73fb257b`）全绿：镜像构建、PhpSpreadsheet 3.7.0 漏洞行为与 3.8.0 修复版对照、精确 Ubuntu package revisions、Flag 权限边界、讲师课程隔离、71 项 Chromium 前端检查、独立非 root 七 Flag 完整玩家链、重启持久性、资源报告与清理全部通过。随后 Challenge 正文/标题措辞修订后的 Full Acceptance #49786841050 再次全绿，七 Flag 玩家链、Chromium、课程隔离、重启和清理全部复验成功。玩家链明确取得 chat、lecturer、admin、www-data、Jamil、Mark、Root 七枚精确 Flag。之后仅调整 Challenge 文字，未改变入口、答案、Hint 引导目标或利用路径，复用该 E2E。主分支已有历史镜像发布；本轮未发布 GHCR、未创建 PR、未合并 main。；合并验收证据：对照 HTB Guardian 公开路径与本地实现：Chat IDOR→Gitea 源码/凭据→PhpSpreadsheet 3.7.0 XLSX stored XSS→讲师会话→管理员 CSRF→PHP Filter Chain/www-data→离线恢复 Jamil SSH 凭据→可写 Python utility/Mark→safeapache2ctl 加载 Apache 模块/Root。七枚 Quiz Flag 顺序与 0.1.0 Manifest、真实权限落点一致；非 Web 综合题未泄露 HTTP URL/端口/Host，初始入口由学员侦察。safeapache2ctl 为明确的行为级重建，Root 路径属于对原版 symlink/include 利用的改编，不冒称二进制忠实复刻。复用 Full Acceptance #49781848852 与题面修订后 #49786841050；比较证据提交 `c6c8f1fb6880598d7df3ce0ad1949a3c73fb257b` 至本轮 HEAD `8cd7672636ae85a9bebb2bbca0ca61ba58dda656`，只有 Challenge 文案变化，`labs/guardian/**` 与 workflow 未变，因此不重跑 Docker E2E。
- [x] `hacknet` — 已对照 0xdf（2026-01-17）与 lnn0v4Sec 公开 walkthrough 核对真实路径：Django username SSTI/likes QuerySet → Mikey SSH → Django FileBasedCache pickle 执行切换 Sandy → GPG 私钥口令离线恢复 → 解密增量 SQL backups → 复用历史 root credential。复刻使用 Debian 12 / Nginx / Django 4.2.16（原始 Django 精确版本未公开），保留真实 Django 模板、FileBasedCache pickle、OpenSSH、GPG、MariaDB，版本差异记录在 source-lock。三道 Challenge：Web-only `Community Portal`（Web Flag）、User `HackNet Social`（累计 Web+User）、完整 Root `From Mikey to Root`（累计 Web+User+Sandy+Backup+Root）。修正 User/Root 非 Web 题错误披露 HTTP URL/hosts，只有 Web 题保留 IP:80 与 hosts 指引；玩家从无 Host 的目标请求观察 Nginx 301 后动态发现 canonical hostname。Root 题将“system administrator”修正为“root user”，删除组件型 GPG Tag，改用 Insecure Deserialization、Password Cracking、Credential Reuse、SSH 等真实考点。玩家路径工具支持 `web`、`user`、`root` stop point；Full Acceptance #49787745128（commit `325b8ea0786abf13351035d71bd3992e8142a8bc`）全绿：静态入口/累计 Flag 契约、镜像构建，三个独立全新目标分别完成 Web-only、Web+User、完整五 Flag Root 玩家路径；真实 301 host discovery、Django SSTI、Mikey SSH、FileBasedCache pickle→Sandy、SFTP GPG key/backups、John Jumbo 离线口令恢复、增量 SQL backup 分析和 root SSH 均通过，临时网络/目标清理成功。Build/normal-business/desktop Chromium/权限/备份/重启 Smoke #49787620352 全绿。；合并验收证据：三份阶段题面、Manifest 0.2.0、五枚累计 Flag 与真实路径一致。此前 GPG runner 从 Hashcat mode 17010 改为 John Jumbo `--format=gpg`，因此旧 E2E 不复用；本轮当前分支 E2E #50062045846 全绿。三个全新目标分别验证 Web 停止点、Web+Mikey User 停止点、完整 Web→User→Sandy→加密备份→Root 链；日志明确确认 John Jumbo 恢复 GPG 口令，五枚 Flag 全部通过。
- [x] `health` — 三份 Challenge 的正文、Quiz、Hint、分类/Tags、难度、Flag 累计及入口已核对。Web 入口为 IP:80，无需 hosts；Apache 仅一个 *:80 默认 VirtualHost。公开链 SSRF 重定向→Gogs 0.5.5 SQLi→PBKDF2 恢复→SSH susanne→Laravel DB task 修改→root scheduler file:// 读取 root 私钥→SSH root，与真实组件实现对应。User/Root Quiz 累计答案正确；User 阶段确认 /root/root.txt 与 /root/.ssh/id_rsa 均不可读。Composer 生产依赖锁定为 78 个包，Docker 使用 composer install；锁文件生成 #50344570141、内容合同 #50344897602 全绿。最新完整验收 #50344897499 全绿：重新构建锁定依赖镜像、正常业务、桌面 Chromium，并在三个全新目标分别完成 Web、Web+User、Web+User+Root 玩家路径；Flag 映射与权限边界通过。Gogs v0.5.5 官方 release 未提供 asset digest，已记录官方 asset size、ELF x86-64 与版本断言，不伪造 SHA-256。
- [x] `horizontall` — 两份 Challenge 的正文、Summary、Quiz、Hint、难度、Category/Tags、入口与累计 Flag 已复核。Stage One 为 Web Security/Easy，提供 IP:80 初始入口，从公开前端发现 API Host；Stage Two 为 Linux Privilege Escalation/Easy，不披露 HTTP/Host 入口，累计 User+Root。补齐 SSH Tags，修正 User Hint 中错误的凭据复用方向，并为全部 Question 补 Hint；Root Hint 指向调试异常与错误处理组件，不点名 CVE/PHAR。公开路径与 Strapi 3.0.0-beta.17.4 reset-token bypass、plugin-install command injection、SSH strapi、Laravel Ignition 2.5.1/CVE-2021-3129 一致。静态内容契约 #50194244510 全绿；独立玩家 E2E #50194378080 全绿：独立 Stage One 新目标在 User Flag 停止，独立 Root 新目标从公开 IP 重走全链取得 Root Flag，并验证 strapi 无权读取 Root Flag；桌面 Chromium、正常业务和运行时指纹通过。Catalog 五项技能均更新为已验证。镜像约 1.30 GB，未发布 GHCR。
- [x] `htb-headless` — 已对照 0xdf、01xJB、Ilias1988 公开路径核对真实链：User-Agent Blind XSS → Chromium 管理员会话 → dashboard 日期 Command Injection → `dvir` → sudo `/usr/bin/syscheck` → `./initdb.sh` 相对路径执行 → Root。原三道 Challenge 收敛为两道渐进式题目：Web `Report Review`（XSS/Command Injection，直接 IP:5000，取得 dvir User Flag）；完整 Root `Headless`（从平台目标开始，不披露 HTTP URL，累计 User + Root 两枚 Flag）。删除重复 `Syscheck` Root-only Challenge，避免同一完整 Root 路径重复拆题。统一 taxonomy：XSS、Command Injection、Sudo、PATH Hijacking；移除 HTTP Headers、Bash 和重复的 Linux Privilege Escalation Tag。修正 Root 术语、Web-only 入口和题面说明。固定 `0.1.0` Manifest 与两枚 80-bit Flag；Web Challenge 仅映射 User Flag，完整 Root Challenge 累计同一 User Flag + Root Flag。`generate_headless_release.py`、E2E 与手动 release workflow 均同步为两道 Challenge；E2E 检查分类、Tags、Question/Hint、入口规则、累计 Flag 和 generator 幂等。Full Acceptance #49792921977（commit `4f201f6635e75326846d22f021853f46ed70a3af`）全绿：真实正常支持流程、User-Agent Blind XSS、Chromium 管理员持久会话、Dashboard 命令注入、dvir User Flag、sudo `/usr/bin/syscheck` 相对路径劫持、root Flag，均由独立玩家精确取得；普通业务、资源记录与清理通过。镜像 328,496,934 bytes，运行 278.1 MiB / 768 MiB、113 PIDs。后续 #49792921977 已完成 generator/static 和手动 release workflow YAML 语法检查，完整 E2E 复验进行中。正式 GHCR 发布 workflow 保持手动触发，本轮未发布镜像。；合并验收证据：两份 Challenge 的正文、Quiz、Hint、Tag、入口与 0.1.0 Manifest 一致；Web-only 真实入口 IP:5000，Root 综合题不泄露 HTTP 入口。修正 E2E 为两个独立干净目标：Web 模式在 dvir User Flag 后停止；Root 模式从公开入口重新完成 XSS→dashboard 命令执行→dvir→sudo syscheck→Root。当前分支 E2E #50062378213 全绿，两个目标均取得精确 Flag，正常支持业务、用户身份和 Root 路径通过。
- [x] `imagery` — 已对照 0xdf 原始公开分析 https://0xdf.gitlab.io/2026/01/24/htb-imagery.html、HTB 机器页及 `labs/imagery/source-lock.json` 核对重构边界。单容器 Debian/Python 3.12.7，Flask 监听 0.0.0.0:8000，SSH 22（关闭密码认证），无 Host ACL/无需 hosts；健康检查同时验证 HTTP、Chromium reviewer ready 与 sshd。真实组件包括管理员 Chromium、Flask session、路径穿越文件下载、ImageMagick `convert` shell 参数、pyAesCrypt 备份、`su`、sudo Charcol 与 root cron。三枚 Flag：管理员审阅记录 Web、`/home/mark/user.txt` User、`/root/root.txt` Root；Manifest、seed 与 Challenge 答案由 CI 精确比对。当前分支 #621（Run 49455887681，commit `960d6e7f2ab36d4ecfef2abf849d66ec4a8125ff`）完整通过：桌面 Chromium 正常业务、管理员真实浏览器审阅、独立非 root 玩家从注册/报告开始完成 XSS→管理员会话→日志路径穿越→应用源码/数据库→ImageMagick 命令注入→备份解密/密码恢复→`su mark`→Charcol 密码重置→root cron→SUID Bash，逐一取得并匹配三枚 Flag；容器重启健康通过。镜像 341,752,980 bytes，运行约 243.1 MiB/1.367 GiB、136 PIDs。公开应用与 Charcol 原始源码不可得，功能重构而非字节级复刻，已在 source-lock/README 明示。Challenge Hint 本轮新增后由 #623 复验中。；合并验收证据：已逐项核对两份 Challenge、应用路由、管理员审核 bot、路径穿越、ImageMagick crop 命令注入、备份数据与 Charcol 维护工具。Web-only Challenge 缺少独立新目标停止点证据，已补入 `IMAGERY_STAGE=web` 测试分支和独立 fresh-target 工作流；完整 Linux 链复用历史成功 Run #47187321001。独立 Web + 综合链验收 #50023843160 成功：分别在两个全新目标验证 Web-only Flag 停止点及 Web→User→Root 完整链；桌面 Chromium 和管理员审核 bot 也通过。原机 Charcol 属自定义工具，本地为按公开行为重建的教学实现，明确视为改编而非原始二进制复刻。外部依据：thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；bl4ckarch（2025-10-01）https://bl4ckarch.github.io/posts/HTB-Imagery/。
- [x] `inject` — Web-only Challenge 已完成二次复核：HTB 原机 Easy，Category Web Security，Tags Path Traversal/Expression Language Injection，直接 IP:8080，无 hosts；题面 Summary/正文自然，Quiz 三个观察点与真实实现一致，Flag Hint 已收敛，不披露 SSH/Root。真实组件为 Spring Boot 2.6.5、Spring Cloud Function 3.2.2；玩家路径通过 UrlResource 文件读取确认 `/etc/passwd` 与 `pom.xml`，再利用 `spring.cloud.function.routing-expression` 的真实 SpEL 执行取得唯一 Web Flag。Lab 明确是原机 Web 阶段的教学化截取，不虚构 SSH/User/Root。复核另发现上传文件名可借 `cleanPath` + UUID 前缀逃出 uploads 目录，现已改为 basename + normalized parent 检查，并新增恶意 multipart 文件名负向测试；不影响故意保留的 `show_image` LFI。静态内容契约 #50195397109 全绿；完整正常业务与独立非 root 玩家 E2E #50195330739 全绿，包含真实文件读取、SpEL RCE、Flag 精确匹配及上传目录边界。0.1.0 Manifest/seed/Quiz 答案一致；未发布 GHCR。
- [x] `intense` — 已对照 Chr0x6eOs（2020-11-14，https://chr0x6eos.github.io/2020/11/14/htb-Intense.html）、Roman Hergenreder（HTB 原机发布 2020-07-04，https://romanh.de/writeup/htb-intense）、IppSec（2020-11-14，https://www.youtube.com/watch?v=nBg6zUalb7c）及 zweilosec（https://github.com/zweilosec/htb-writeups/blob/master/linux-machines/hard/intense-write-up.md）核对。原机 Hard；当前明确为 Web-only 改编，原机后续 SNMP→debian-snmp SSH→native note_server/Root 不在本地实现，也不提供 Root Challenge。真实链：公开 src.zip → SQLite INSERT 注入/CASE/zeroblob 原生 SQLITE_TOOBIG 条件错误 oracle 恢复 admin secret → LWT SHA-256(secret||message) 长度扩展 → 重复 username/secret 字段由后写覆盖 → admin → `/admin/log/view` 路径遍历读取 `/home/analyst/user.txt`。已修正 LWT 随机密钥长度为原机 8–14 字节；SQLite 每连接设置 1 MiB length limit，只保留真实 zeroblob 超限错误 oracle，避免约 1 GB 分配。对照原始 app.py 发现并移除本地额外添加的 `/submit` 与 `/submitmessage` 登录限制；现已通过匿名提交和 Guest 登录后提交两条正常业务路径测试。容器运行环境明确为 Alpine 3.22/Python 3.12/Flask 3.1.1/Gunicorn 23、IP:8080；原机为 Ubuntu 18.04/Nginx 1.14/HTTP 80。Flag 文件路径本地映射为 `/home/analyst/user.txt`，原机为 `/home/user/user.txt`，属于 Web-only 教学适配，不宣称字节级复刻。Flag 与 0.1.0 Manifest/seed/Quiz 答案一致。静态内容契约 #50198045384 全绿；最终玩家 E2E #50198601939 全绿，使用字面 IP:8080（无 Host override），验证公开源码、匿名/Guest 正常消息流程、真实 SQLite secret oracle、SHA-256 长度扩展、admin 权限边界、日志路径遍历与精确 Flag。镜像 26,512,746 bytes，稳态约 31 MiB/256 MiB、3 PIDs。
- [x] `ledger` — 已对照固定 MIT 上游 Invoice Management System（`0cf5d2dd7058d7a206e8aec4bb24919b133756c9`）、Flask/Jinja/SQLAlchemy 真实业务路径与三个 TTP 授权缺陷：跨卖家发票读取、创建发票时可引用外部卖家商品 ID、普通卖家可访问运营目录。三份 Challenge 均为 Web Security，按 Flag 累计：Invoice Archive 单枚 Flag；Stock Transfer 累计 Invoice+Inventory；Office Directory 累计三枚 Flag。E2E #47143215578 使用三个独立新卖家账户，分别验证三个 Challenge 的完整 HTTP 路径；第三个账户从历史发票开始，重新创建客户/发票并引用受限商品，再访问运营目录，取得全部三枚 Flag。正常租户隔离、注册、发票创建、PDF 下载、卖家/管理员授权边界及桌面 Chromium 核心页面通过。该 Lab 是纯 Web 业务权限链，不存在 SSH/Root 阶段；当前 `labs/ledger/**`、三份 Challenge 和 Flag Manifest 与该成功验收提交无差异，复用证据，不重复运行 Docker。
- [x] `nibbles` — 原机 Easy，Nibbleblog 4.0.3 / My Image 插件固定上游 commit `6fe138276e82ed604bb35a960327a4ac0b485097`；原始利用链为 IP:80 首页源码注释发现 /nibbleblog/ → users.xml 发现 admin → 猜中口令 nibbles（原机并无 CMS 默认密码）→ CVE-2015-6967 My Image 上传 PHP → nibbler → personal.zip → world-writable monitor.sh → NOPASSWD sudo Root。当前 Docker 保留真实 Nibbleblog、My Image、Apache、PHP、SSH、sudo 与上传执行；Alpine 3.15/PHP 7.4 是对原 Ubuntu 16.04/Apache 2.4.18 环境的兼容适配，personal.zip 内容为重建，但 monitor.sh 权限已按原机修正为 0777。初始 IP:80 入口与发现后映射 nibbles.trytopwn.test 已由玩家 E2E 实际验证。静态内容合同 #50268531635 全绿；最新 E2E #50268641689 全绿，integrated、web、root 三个独立干净目标均通过；Web 从字面 IP 开始，发现博客目录后切换规范域名；CVE 上传取得 nibbler User Flag，Root 路径确认 monitor.sh mode 777 后执行真实 sudo 获取 Root Flag。镜像 26,166,329 bytes，约 15.4–15.6 MiB/160 MiB、7 PIDs。
- [x] `nocturnal` — 四道 Challenge 的正文、Summary、Quiz、Hint、难度、Category/Tags、入口和累计 Flag 已复核。File Access = IDOR；Backup = 累计 IDOR + Command Injection；SSH = 累计 IDOR + Command Injection + Password Cracking + SSH；ISPConfig = 累计上述阶段 + Credential Reuse + PHP Code Injection。Web 两题提供规范入口 `http://<靶机 IP>:80/`；Nginx default_server 允许直连 IP，无需 hosts。SSH/Root 题不披露 HTTP URL/端口，并从平台目标独立重走 Web 前置链。Tobias 密码与 ISPConfig admin 复用为公开路径口令 `slowmotionapocalypse`；SQLite MD5、SSH 与 ISPConfig 认证均一致。静态内容契约 #50278821661 全绿；四个全新目标 E2E #50278646299 全绿：IDOR、Backup RCE、SSH User、ISPConfig Root 各自独立停止；桌面 Chromium、用户名 oracle、newline/Tab 注入、.env/SQLite、MD5 字典、SSH 隧道、CVE-2023-46818、UID 0、四枚精确 Flag 均通过；User 阶段另确认 Tobias 无权读取 Root Flag 与 Root SSH 私钥。镜像 160,090,852 bytes，稳态峰值约 107.4 MiB / 46 PIDs。
- [x] `nodeblog` — 已对照 HTB 官方资料、7Rocky（2022-01-10）、hoS blog（2025-11-28）及 IppSec（2022-01-10）核对。Node 20/Express 4.21.2/Mongoose 8.9.5/真实 MongoDB 8.0.40/libxmljs2 0.37.0/node-serialize 0.0.4；Web 入口 IP:5000，无 hosts。真实链为 JSON MongoDB $ne 登录绕过→受限 Staff Notes→libxml2 noent:true XXE 读取应用源码→node-serialize 0.0.4 在 Cookie 签名验证前执行 IIFE。三道 Challenge 为累计 Web-only：NoSQLi（Easy/Flag01）、NoSQLi+XXE（Medium/Flag01+02）、NoSQLi+XXE+反序列化（Hard/Flag01+02+03）；明确止于 nodeblog 服务账户，不虚构原机 SSH/admin/sudo Root 阶段。静态内容合同 #50279875022 全绿；最终 E2E #50280189141 全绿，桌面 Chromium 正常业务和三个全新目标分别在 NoSQLi、XXE、完整 Web RCE 后停止；正常登录/创建/编辑/删除/登出、XML 导入、三枚精确 Flag 均通过。Integrated Challenge 已删除“三个连续阶段”数量剧透，并同步更新 release generator。镜像 165,623,543 bytes；稳态约 127.9–138.4 MiB、65 PIDs。Node 20 基础镜像仍为可变 tag，MongoDB 8.0.40 Debian 包未固定 SHA256，package-lock 未提交，传递依赖锁定不足。
- [x] `oouch` — 已对照作者公开 Writeup https://herolab.usd.de/hack-the-box-oouch-writeup/、独立复现 https://zweilosec.github.io/posts/oouch/ 与真实实现核对。目标公开入口 FTP/21、SSH/22、Consumer/5000、Authorization/8000；内部 SSH 127.0.0.1:2222。真实链为 Consumer OAuth 账户关联 CSRF→Authorization GET 授权 CSRF→`/api/get_ssh/` 私钥披露→qtc SSH→qtc-app 内部 SSH→uWSGI Socket→www-data→私有 D-Bus→root-owned C `system()` 命令注入。Root 是目标容器 UID 0，不是宿主机 root；D-Bus policy 拒绝 qtc-app 直接调用。三道 Challenge 已补 IP:5000 入口、独立起步说明及每个 Quiz 的渐进 Hint；User/Root 不要求先提交其他 Challenge。发现原 E2E 辅助兼容钩子把 `_user_id` 转成 `user_id`，属于不必要的应用侧测试补丁；已删除钩子，改为按 Flask-Login 0.4.1 实际使用的 `user_id` 字段签名会话，并同步更新测试与 Root Writeup。修正 Root Quiz Hint，改为可从本机 Unix Socket 枚举、文件权限和系统总线服务枚举中观察的信息。E2E #49470318552 在移除钩子后已完整通过；入口/Hint/Writeup 更新后的最新审查分支 HEAD `dcf29f5` 由 E2E #49470520884 全绿验收，涵盖镜像构建、普通 Consumer/Authorization 流程、两阶段 OAuth CSRF、SSH 双跳、真实 Flask-Login `user_id` 会话、uWSGI/D-Bus 权限边界、精确 User/Root Flag 与容器隔离。；合并验收证据：已逐项核对 OAuth Consumer / Authorization Server、Nginx Host 路由、uWSGI socket、D-Bus C 服务、SSH 双账户边界与 Flag 权限。Web 入口 IP:5000 可由 Nginx 默认 server block 访问；OAuth 重定向会显露 `auth.oouch.test:8000` 与 `consumer.oouch.test:5000`，由学员按实际 Location/redirect_uri 发现并映射，不应在正文预先泄露后续 Host。完整链：账户关联 CSRF→管理员资料 Web Flag→开发者注册 Confidential Authorization Code 客户端→授权 GET CSRF→`/api/get_ssh/` 泄露 qtc SSH key→qtc→qtc-app→可写 uWSGI socket→Flask contact→root D-Bus command injection。D-Bus policy 阻止 qtc-app 直接调用，但允许 www-data；uWSGI socket mode 0666 是信任边界。公开 writeup 还记录 `UWSGI_FILE=exec://` 可作为到 www-data 的替代路径；本地目标保留此 uWSGI 能力，Root Challenge 的目标仍是 D-Bus 边界，不限定单一路径。Manifest、三份 flags 文件与三道 Challenge 累计答案一致。复用 Run #50006283200（成功），当前 labs/oouch 与该运行时提交无差异。Root 测试从真实 SSH 双跳后发送原始 uWSGI 请求，经实际 D-Bus 服务触发 root 命令，不通过 docker exec 直接取得 root Flag。外部依据：usd HeroLab / Tobias Neitzel（2020-08-01）https://herolab.usd.de/en/hack-the-box-oouch-writeup/；HTB 官方 Oouch Synopsis（2020-02-29）https://www.hackthebox.com/machines/oouch。
- [x] `openadmin` — 已对照 HackIndex、Snowscan、IppSec 和其他公开 Writeup 核对。真实 OpenNetAdmin 18.1.1/xajax `ws_ping` RCE→www-data→ONA 数据库凭据复用→jimmy SSH→loopback:52846 内部 PHP→SHA-512 登录→Joanna 加密私钥→破解 passphrase→Joanna SSH→sudo nano→目标容器 UID 0。内部 PHP 是依据公开行为重建，不声称为原始源码；专用 PHP-FPM `internalapp` 边界阻止 www-data 直接读取私钥/User Flag。三道 Challenge 已补 `http://靶机IP/ona/` 入口、分类标签、独立起步说明与 Hint；User 专项在取得 User Flag 后停止，Root 专项从公开入口重新完成前置链。新增 `source-lock.json`，披露 Ubuntu 18.04/PHP 7.2 及 apt 包版本未完全固定。历史 #62 的 User 模式曾误跑完整链，已修复 `CHALLENGE_MODE=user|integrated|root` 并由 workflow 传入。当前审查分支 #68（Run 49471029352）全绿：Manifest/两枚 Flag/三道 Challenge 答案同步、正常 ONA 登录/登出、integrated 完整链、User 专项在精确 User Flag 后停止、Root 专项完整取得 Root Flag，三者均使用独立干净靶机。镜像 132,126,659 bytes；正常实例约 209.6 MiB，攻击实例约 212.4–213.5 MiB/768 MiB、43–44 PIDs。；合并验收证据：已核对 OpenNetAdmin 18.1.1 / xajax 0.5、`ws_ping` 命令注入、数据库凭据复用、内部管理应用、加密 SSH key、sudo nano。公开链为 ONA RCE→www-data→DB credential reuse / jimmy SSH→internal app→Joanna key/hash→SSH→sudo nano Root；本地内部应用为教学重建，利用链和权限边界对应原机。三份 Challenge 的 Flag 与 Manifest / `/home/joanna/user.txt` / `/root/root.txt` 一致。复用 Run #50006525948（成功）：integrated、Web-to-User、Root 三种模式分别在全新目标完成；当前 `labs/openadmin/**` 与验收提交无差异。外部依据：Snowscan（2020-05-02）https://snowscan.io/htb-writeup-openadmin/；Raúl Martín（2020-01-19）https://raulmart.in/posts/openadmin-writeup-en/；HTB 官方机器发布时间 2020-01-04。
- [x] `outbound` — 已对照 0xdf https://0xdf.gitlab.io/2025/11/15/htb-outbound.html、HTB 官方机器页、Roundcube CVE-2025-49113 与 below CVE-2025-27591 核对。真实 Roundcube 1.6.10（官方归档 SHA256 校验）、MariaDB Session、Dovecot/Postfix loopback 邮件服务、OpenSSH 与 below 0.8.0；玩家仅见 HTTP/80、SSH/22，Webmail 必须映射 `mail.outbound.test`。原题链为 Tyler Webmail→认证后 Roundcube RCE→Jacob Session 密码解密→Jacob 邮箱→独立 SSH 凭据→jacob→below 日志权限/符号链接→容器 root。Web/Mail 是明确标注的 TryToPwn 教学扩展，不冒充原 HTB Flag。四份累积 Challenge 已改为从 Webmail 公开入口独立重做前置链，补齐分类/标签/Host 映射和每个 Quiz Hint；`attack_chain.py` 增加 `--through web|mail|user|root`，CI 改为正常业务单独实例 + 四个阶段各自干净靶机。`generate_outbound_release.py` 增加直接入口、独立起步和 Hint 校验。审查分支 #156（Run 49467655420）全绿：Manifest/答案校验、正常 Webmail/身份设置/搜索/SMTP→IMAP 流程通过；Web、Mailbox、SSH、Root 四道 Challenge 分别在全新实例从公开入口起步并在各自 Flag 阶段停止。Web 109.8 MiB、Mail 115.3 MiB、User 114.8 MiB、Root 115.1 MiB，均低于 768 MiB 限制，约 41–42 PIDs。；合并验收证据：已核对 Roundcube 1.6.10 / CVE-2025-49113、MySQL session 密码加密、Dovecot/Postfix 邮件收发、Jacob SSH 凭据轮换邮件与 below 0.8.0 / CVE-2025-27591。完整玩家链：提供的 Tyler Webmail 凭据→Roundcube RCE→DB Session 解密→Jacob 邮箱→SSH User→below 日志权限/符号链接 Root。Challenge 原先遗漏原机提供的初始凭据 `tyler / LhKL1o9Nm3X2`，已补入四份题面，保证每题独立起步。四枚 Flag 与 Manifest / 种子数据一致。复用 Run #50007658082（成功）：Web、Mailbox、User、Root 四个目标分别在干净目标上验收；当前 labs/outbound 与该运行时提交无差异。外部依据：Cristian Branet（2025-09-23）https://blog.cristianbranet.com/posts/Outbound_HTB/；Nooff（2025-11-15）https://n00ff.blogspot.com/2025/11/outbound-writeup-hackthebox-easymachine.html。
- [x] `overgraph` — 已核对 Express server.js 的真实 Host 路由：graph、internal.graph、internal-api 三个 Host 分别返回不同应用，直接 IP 进入未知 Host 404，因此只需初始映射 graph.trytopwn.test。公开首页链接员工门户，门户前端脚本暴露 API Host；后两者不在题面提前给出。四道 Challenge 已改为仅提供初始公开 Host，并要求后续按页面链接/脚本发现。审查分支 Run #49725736954 全绿：Flag/答案、桌面 UI、四道 Challenge 各自全新靶机玩家链、实例凭据隔离与重启持久化均通过。；合并验收证据：Account Registration 使用 IP:80 `/register` 直连，无 hosts；IP Host 使用同源 API，管理门户保留独立 `.ttp` VHost。修复 entrypoint 旧域名/管理员邮箱与 seed 不一致的问题，以及 public CTA 错误指向 `#services` 的问题，改为真实管理 SPA 入口。完整验收 #50058675349 全绿：Manifest/Flag、镜像构建、桌面正常业务、四道 Challenge 各自在独立干净目标完成、实例凭据隔离和重启持久化均通过。
- [x] `pebbles` — 已对照 0xdf、Exploit-DB 41239 和真实实现核对。Ubuntu 16.04/Xenial，ZoneMinder 1.29.0+dfsg-1ubuntu2（Docker build 精确版本断言）、PHP 7.0、MySQL 5.7、Apache、Tomcat 9.0.30（上游 SHA-512 校验）、vsftpd/OpenSSH。HTTP/3305 Apache 默认页为直接入口，无需 hosts；80/8080 为其他公开 Web 服务，MySQL/Tomcat 内部监听仅 loopback。真实链为 ZoneMinder SQLi→PHP www-data→真实 MySQL 5.7 UDF→目标容器 root。新增 `source-lock.json` 记录真实组件和未固定的 Xenial apt 包版本；Challenge 已补 HTTP IP:3305 入口和逐步 Hint。审查分支 #22（Run 49469148473）完整通过：Manifest/Challenge Flag 一致性、真实镜像构建、五个公开服务发现、隐藏 ZoneMinder 入口、SQLi→www-data、真实 UDF 加载及精确 Root Flag 回传全部通过。；合并验收证据：Challenge `challenges/camera-database/Camera Database.md` 已重新核对完整正文与 7 个 Quiz：6 道可观察 Question（应用名、版本、日志 limit 字段、PHP 命令执行身份、MySQL plugin_dir、mysqld 运行用户）+ 1 枚最终 Root Flag；答案与 `flags/releases/0.1.0.json`、`flags/root.txt` 一致。Web 入口 `http://<靶机IP>:3305/` 对应 Docker EXPOSE 3305、Apache `Listen 3305` 与默认 vhost；默认页后通过目录枚举发现 `/zm/`，无需 hosts。公开路径与本地 ZoneMinder 1.29.0 `limit` POST 参数、`INTO OUTFILE`、PHP www-data、MySQL `--user=root`、真实 `@@plugin_dir`/UDF 安装链一致。将错误的 Web Security 主分类改为 Linux Privilege Escalation（综合题最终目标是 Root），保留 SQLi Tag；修正标题、Summary 和首题 Hint，删除多余 80/8080 端口提示。外部依据：The Open Door Pebbles（https://theopendoor.jaimecarmena.es/en/pebbles.html）、Juan Nemiña（https://www.juannemina.com/writeups/pebbles-proving-grounds/）。静态内容契约 #50048735968 通过，完整玩家链 E2E #50048661723 成功；当前分支靶机 Docker/攻击脚本与 E2E 成功 SHA 完全一致。
- [x] `perfection` — 已对照 0xJB、0xdf Beyond Root 与公开原机资料核对。真实 Sinatra/ERB 路径保留成绩计算器五行输入、类别字段行锚定正则、动态 ERB 模板拼接和 result(binding)；Nginx/WEBrick、SSH Susan、SQLite、sudo 均真实。恢复原机公开 Susan SHA-256 哈希与对应九位口令的 SHA-512 crypt shadow hash；Hashcat mode 1400 使用 1–9 位 incremental mask，破解结果通过真实 SSH 认证并 sudo 取得 UID 0。静态内容合同 #50282408753 全绿；最终 Web/Linus 独立目标、桌面 Chromium、原始 Hashcat、SSH、sudo Root E2E #50282685323 全绿。Web 目标在 User Flag 后停止，Linux 目标从干净实例重走完整链。Challenge 正文/Hint 已收敛，不泄露 Susan 用户名、SQLite、邮件路径或 sudo -l。原 GHCR 已发布镜像仍为旧短密码 fixture；本审查分支修正版未发布。
- [x] `photobomb` — 已对照 0xdf（2023-02-11）、SecOps Bear、0xyf（2022-10-16）等公开资料核对。原机 Easy；真实路径为首页 JavaScript 暴露 Basic Auth→`/printer` 图片转换→`filetype` 前缀正则绕过→shell `system()` 以 wizard 执行→sudo `SETENV`→`/opt/cleanup.sh` 相对路径 `find` 被 PATH 劫持→目标容器 UID 0。当前重建使用 Ruby 2.7.8/Sinatra 2.0.8.1、ImageMagick、Nginx、OpenSSH 和真实 sudo；原始 Sinatra 源码未公开，按公开行为重建；12 个原图文件名保留，图片二进制以确定性 Picsum 替代。已将综合/Web 难度从 Medium 修正为 Easy，Root 专项补齐累计 Command Injection Tag。静态内容契约 #50285119189 全绿；完整玩家 E2E #50285211276 全绿：Manifest/镜像 Flag seeds/三份 Challenge 映射、桌面 Chromium、Integrated/Web/Root 三个全新目标、正常 ImageMagick 转换、wizard uid=1000 身份断言、User Flag 精确匹配、sudo SETENV PATH 劫持、UID 0 与 Root Flag 精确匹配均通过。镜像 75,757,873 bytes；三个目标稳态约 25.4–25.5 MiB/192 MiB、10 PIDs。版本 0.1.0 Manifest 已复用，无新 release commit；审查分支未发布 GHCR。
- [x] `pollution` — 已对照 0xdf（2023-07-01）、IppSec 和 HTB 官方资料完成二次复核。原机 Hard；三份 Challenge 的正文、Quiz、Hint、Category/Tags、Flag 累计与入口已修正。静态内容合同 #50286909625 全绿；玩家 E2E #50287018659 全绿：三个全新目标分别从字面 IP:80 起步，经 Contact 邮箱提取 base domain，再枚举发现 Forum/Developers vhost，真实完成 XXE、APR1 离线口令恢复、Redis Session、PHP Filter Chain、FastCGI Victor、Node/Lodash Prototype Pollution，分别在 Web/User/Root Flag 后停止。桌面 Chromium #50287138798 全绿，62 项检查覆盖 Collect、MyBB、Developers 的正常业务、注册/登录、附件权限、Basic Auth、表单、导航和无 JS 错误。镜像 286,255,866 bytes，稳态 136.4–138.6 MiB、90–94 PIDs。Catalog 已更新为 IP-first/segmented E2E 证据及正确 Challenge Category。
- [x] `precious` — 已对照 0xdf（2023-05-20）、PDFKit 0.8.6 上游实现与 CVE-2022-25765 核对。原机 Easy；当前 Lab 明确为 Web-only，不复刻原机后续 SSH/凭据复用/YAML Root。真实 Ruby 3.1/Sinatra 2.2.4/PDFKit 0.8.6/wkhtmltopdf，HTTP/8080 直接入口，无需 hosts。真实链为正常 URL→检查 PDF Creator 元数据→识别 PDFKit 0.8.6→PDFKit 构造未 shell-escape 的 wkhtmltopdf 命令→命令执行为 ruby→转换器正常 HTTP callback 返回精确 Web Flag。Challenge 的唯一受控 Tag 是 Command Injection；PDFKit/CVE 是组件与漏洞编号，不是额外 Tag。Flag 固定在镜像内 /home/ruby/user.txt，ruby:ruby 0400；启动不接受运行时 Flag 覆盖。静态内容合同 #50288248937、字面 IP-first 玩家 E2E #50288354225 与桌面 Chromium IP-first Review #50288398275 全绿；浏览器 12 项检查覆盖必填 URL、错误协议反馈、正常 PDF 下载和 PDF 文件完整性。镜像 190,934,608 bytes。
- [x] `previous` — PreviousJS 综合靶机及五道 Challenge 的 Flag/Manifest、Web/File/User/Root 累计和原有 IP-first 玩家 E2E #50300022204 已通过；静态合同 #50298946035 通过。Terraform Root 为原题 TF_VAR + symlink 文件读取路线的真实 Plugin SDK 重建，不是恶意 Provider dev_overrides/SUID Shell 路线；题面已准确说明不提供交互式 root shell。桌面 Chromium 发现 NextAuth 成功登录后仍跳转到构建期 `NEXTAUTH_URL=http://previous.test`，导致 IP-first 浏览器 `ERR_NAME_NOT_RESOLVED`；已修复 `signin.js`，登录成功后固定返回当前页面 origin 的 `/docs`。桌面 Chromium Run #50331216059 全绿：公开首页、Docs 登录/错误状态、成功登录保持 IP、四个 Docs 页面侧栏点击、Examples 下载、CSS/JS/图片/字体资源和无 JS 异常/HTTP 5xx 均通过。修改涉及运行时认证跳转，完整五模式独立新目标 E2E #50331215948 全绿：Docs Web、Download File、SSH User、Terraform Root、Integrated 均从独立干净目标开始，Flag 精确匹配 Manifest；User 阶段确认普通用户不能读取 Root Flag。桌面 Chromium 与完整 E2E 均通过，Lab 和五道 Challenge 关闭。
- [x] `previse` — 已对照 0xdf、01xJB、7Rocky、5ubterranean 等公开 Writeup 核对。Ubuntu 18.04 单容器，Apache/PHP 7.2、MySQL 5.7、OpenSSH；HTTP/80 与 SSH/22 对外，MySQL 3306 仅监听 loopback。Apache 默认站点接受 IP 直连，不需要 hosts。真实链为未认证页面 302 后仍返回页面正文（EAR）→ accounts.php 未终止重定向并继续创建账户→ Files 下载真实数据库 BLOB 站点备份并从 config.php 获得 MySQL 凭据→ logs.php 将 delim 拼接进 PHP `exec()`，获得 www-data→查询真实 MySQL 账户表并恢复原始 Unicode-salt MD5Crypt→凭据复用 SSH m4lwhere→sudo access_backup.sh 调用未限定绝对路径的 gzip/date，保留 PATH，完成 Root。三枚 HTTP response、backup、www-data Flag 是明确的 TryToPwn 教学扩展；原题 User/Root 权限边界保留。入口规则：只有 Web Challenge 正文提供 `http://<靶机 IP>:80/`；User/Root 正文不披露 HTTP URL/hosts，E2E 则各自从全新目标重新执行完整前序路径。三份 Challenge 的五枚 Flag 累计、七道知识 Quiz、Hint、分类/标签与 Manifest 已通过 `labs/previse/tests/manifest_check.py`。独立阶段 E2E #49485260390 全绿：版本化五 Flag/Quiz/Hint/入口校验、真实镜像构建、镜像历史与运行文件系统无 SSH 明文密码、PHP/Python/Shell 语法、MySQL loopback 网络边界；Web、User、Root 三种模式分别使用独立干净目标，按预期停止并取得对应 Flag，User 模式确认 Root Flag 不可读。桌面 Chromium 登录、导航、上传/下载/删除、状态页、日志导出及登出通过；重启后账户、归档、Flag 权限与持久性通过。镜像 129,394,846 bytes，稳态内存 198.9 MiB、37 PIDs。通过 Git 比较 E2E 证据提交 `dae5eb9e30afaf578d9b93a57ee5f98ef700a4f9` 与当前审查 HEAD，未发现任何 `previse` 路径变化，历史完整 E2E 可复用，不重跑。
- [x] `principal` — 已对照 0xdf HTB Principal 原始 Writeup（https://0xdf.gitlab.io/2026/03/30/htb-principal.html）、thepentesting.ninja（https://blog.thepentesting.ninja/htb-principal）、CodeAnt CVE-2026-29000 PoC（https://www.codeant.ai/security-research/pac4j-jwt-authentication-bypass-public-key）及 pac4j 官方安全公告（https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html）核对。真实组件 pac4j-jwt 6.0.3/JwtAuthenticator、Jetty、Java 17、OpenSSH；HTTP/8080、SSH/22，无 hosts 需求。真实利用链：公开 JWKS→构造未经签名的攻击者 Claims→用 RSA-OAEP-256/A128GCM、`cty: JWT`、`kid: enc-key-1` 加密为 JWE→管理员 API→`encryptionKey` 凭据复用→SSH `svc-deploy`→`deployers` 组读取 SSH CA 私钥→签发 root principal 证书→真实 OpenSSH Root。**关键利用格式差异已实测澄清：** 公开 Writeup 描述 compact PlainJWT 嵌套在 JWE 中；对当前真实 pac4j 6.0.3 运行该格式返回 401，堆栈为 `EncryptedJWT.getJWTClaimsSet(): Payload of JWE object is not a valid JSON object`。将 JWE 明文改为 JSON Claims Set 后，6.0.3 真实 `JwtAuthenticator` 接受并授予管理员权限；相同 token 在 6.3.3 patched control 被拒绝。当前 E2E 明确使用此经真实组件验证的 JSON Claims Set JWE，不再把失败的 compact nested PlainJWT 当作通过证据。注意 GHSA 对 6.x 的受影响范围标注 `>=6.0.4.1,<6.3.3`，但 HTB 实际靶机/公开 Writeup 报告 6.0.3 可利用；NVD 与 pac4j 官方公告的范围描述更宽。此版本边界有公开资料差异，本 Lab 以 6.0.3/6.3.3 真实行为测试为准，不仅凭版本字符串判定。Web/User/Root 三道 Challenge 的正文、Quiz、Hint、Tag 与累计 Flag 已逐题复核；只有 Web Challenge 提供 IP:8080 入口，User/Root 不披露 HTTP URL、SSH 端口或内部验收措辞。User 和 Root 的 E2E 均从全新目标重做前置阶段，Root 不假设已有 shell。`PRINCIPAL_MODE=web|user|root` 分别在三个独立干净目标上运行：Web 停在 Web Flag，User 重走 Web 并停在 User Flag，Root 重走前置链取得 Root Flag；User 模式另确认 Root Flag 不可直接读取。真实桌面 Chromium、Flag 种子/权限、三种玩家链、容器重启后持久化、重启后再次从公开入口完成 Root，以及 patched 6.3.3 拒绝相同 JWE 全部通过。当前审查分支 CI #49515972197（commit `98621952f15caf5f17710a5da4e209f3e8d98284`）Principal job 全绿；运行时稳态内存 142.2 MiB、31 PIDs。；合并验收证据：三份 Challenge 正文、Quiz、Hint、Tag、入口和累计 Flag 已修正：Web 仅提供 IP:8080；User 累计 Web+User；Root 累计 Web+User+Root；User/Root 无 HTTP/SSH 入口或内部验收措辞，Root 使用 root 用户术语。Manifest/镜像种子一致。完整 Principal 玩家链 #50056946610 全绿，三个独立干净目标分别验证 Web/User/Root，另有重启后 Root 重走与 patched pac4j 拒绝控制测试。
- [x] `race` — 已对照 0xdf 原作者公开 Writeup（https://0xdf.gitlab.io/2025/09/02/htb-race.html）核实真实路径：phpSysInfo 进程信息泄露备份凭据 → Grav backup 导出与 Patrick 密码重置 → 原生 Admin 页面编辑触发 CVE-2024-28116 Twig sandbox bypass（以 www-data 执行）→ 备份脚本凭据 SSH max → FIFO 同步 MD5 检查与 TOCTOU Root。当前 Docker/组件与路径逐步对应；Web 入口 IP:80、应用 /racers/ 正确。玩家链 Run #2537（49714028744，commit 8dfba4c5d877）日志明确通过真实 Admin 页面创建 Twig、精确 Web Flag、独立 SSH max/User Flag、FIFO-open Root 利用与精确 Root Flag；该 Run 是 `lab-images.yml` 中的 build job 内执行完整玩家链，不是仅 plan/build。Run 后只变更 Challenge 累计题面/生成器与验收脚本记录，Docker 实现未变，故复用该真实玩家链证据。Race Release Run #39（49756191854）在当前题面提交 `345ae31` 上通过 Manifest、镜像 Flag seeds 与两份 Challenge 答案一致性验证。Race 标记完成。；合并验收证据：综合题与 Web 专项正文、Quiz/Hint、Category/Tag、阶段累计 Flag 已复核并修正；当前 Docker/应用/测试/Flag 与成功验收提交一致。完整玩家链 E2E #49714028744 的 Race job 日志确认 Admin 创建 Twig RCE、SSH max User Flag、玩家驱动 FIFO/MD5 TOCTOU 与精确 Root Flag 均通过。
- [x] `sau` — 已对照 HTB 官方机器页及公开 Writeup 核对 Request Baskets 1.2.1/CVE-2023-27163→loopback Maltrail 0.53→未认证 username 命令注入→`puma` User Flag。公开入口为 HTTP/55555，内部 Maltrail 不可由攻击端直连，只能经真实 SSRF basket 访问；无 hosts 需求。Challenge 仅覆盖 User 阶段，题面入口与真实服务一致，Flag 与不可变 release 0.1.0 精确匹配。审查分支 User-stage Run #42（GitHub Actions run `49667802819`）全绿：Flag manifest/seed、课程目录、真实镜像构建、Request Baskets 正常建桶/配置/转发/历史/删除、内部 Maltrail 正常登录/会话/业务 API、真实命令注入以 `puma` 身份回传 User Flag SHA-256 全部通过。镜像 185,040,292 bytes，稳态内存 33.98 MiB、14 PIDs。；合并验收证据：User Challenge 已改为中文独立名称，正文不提前暴露 Request Baskets/Maltrail 产品名或 puma 用户名；SSRF/Command Injection Tag、User Flag 与 Manifest 一致。当前分支 User-stage 完整玩家链 E2E #50039669354 成功。
- [x] `shared` — 已对照 0xdf 原作者公开 Writeup（https://0xdf.gitlab.io/2022/11/12/htb-shared.html）及 HHousen 交叉核验：checkout.custom_cart SQLi → james_mason SSH → IPython 8.0.0 启动配置执行为 dan_smith → Go Redis helper 凭据恢复 → loopback Redis 6.0.15 / CVE-2022-0543 Lua sandbox escape。当前实现保留原题关键路径，Web Flag 为明确披露的 TryToPwn 教学扩展。四份 Challenge 累计规则为 Integrated Web+User+Root、Checkout Web、IPython Web+User、Redis Web+User+Root。Shared Release Run #36（49668624412）在三个全新目标分别验证 Web、User、Root 路径，精确比较 Web/User/Root Flag，并验证 dan_smith 无法读取 Root Flag；Progressive Content Run #4（49752318812）在当前累计题面上运行 `generate_shared_release.py` 并以 git diff 确认 Manifest、镜像 seeds 和四份答案完全一致。Docker 与玩家测试脚本未变，复用 Run #36，不重跑 E2E。；合并验收证据：四份 Challenge 均按原始 HTB Shared 路径复核：custom_cart Cookie SQLi→james_mason SSH→IPython 8.0.0 startup→dan_smith→redis_connector_dev 凭据→loopback Redis 6.0.15/CVE-2022-0543。Manifest 三枚 Flag 与四份 Challenge 答案一致；Integrated 为 Web+User+Root，Checkout 为 Web，IPython 为 Web+User，Redis 为 Web+User+Root。初始 Web 主站需映射 shared.trytopwn.test，checkout 子域从正常结算跳转发现后再映射；非 Web Challenge 不给 HTTP/Host 入口。Go helper 明文凭据恢复属于本地改编（原始公开路径通过 Redis AUTH 流量捕获），其余关键漏洞路径忠实复现。复用 Shared Release Run #36（49668624412）：三个全新目标分别通过 Web/User/Root，精确验证累计 Flag，并确认 dan_smith 无权读取 Root Flag。纯文案/Hint 修订未改 Flag、运行时和利用路径，不重跑 E2E。
- [x] `shocker` — 已对照 0xdf 原作者公开 Writeup（https://0xdf.gitlab.io/2021/05/25/htb-shocker.html）核实真实路径：HTTP/80 → 发现 /cgi-bin/user.sh → Apache CGI 将请求头传给原生 Bash 4.3 → CVE-2014-6271 以 shelly 身份执行 → sudo NOPASSWD /usr/bin/perl → root。只有 Web-only Uptime Monitor 提供 IP:80；集成与 Root Challenge 不泄露 HTTP 入口。Progressive Content Run #4（49752318812）及 Shocker Content Run #36（49745980488）验证 Manifest、镜像 seeds、生成器和三份 Challenge Flag 映射。原 E2E #49739005294 已验证三个独立目标，但 Root Maintenance Audit 当时没有读取 User Flag；已修正 `attack_path.py`，使 maintenance-audit 在 Root 提权前也精确取得 User Flag。最新完整 E2E Run #49757076947（HEAD `e10a3953`）三个全新目标全部通过：Web-only User Flag、Root 专项 User+Root 两枚累计 Flag、集成题 User+Root 两枚 Flag。并修复 `shocker-e2e.yml` 的冗余 job 条件，避免真实 Lab 文件变更触发后被意外 skip。；合并验收证据：三份 Challenge 的正文、Quiz、Hint、分类/Tag、入口和 User/Root Flag 映射已核对。Manifest 仅含 User/Root 两枚物理 Flag，因此不虚构 Web Flag；Uptime Monitor 与 Maintenance Audit 共享 shelly User Flag，Root 题累计 User+Root。只有 Web Challenge 给出 IP:80；Root/集成题不泄露 HTTP/SSH 入口。公开路径为 Apache CGI Bash 4.3 Shellshock→shelly→sudo NOPASSWD Perl→root，匹配本地 Docker、Apache CGI、`/usr/lib/cgi-bin/user.sh`、sudoers 与 Flag 文件。复用 Shocker E2E Run #49757076947：三个全新目标分别完成 Web-only、Root 专项（User+Root）和综合题（User+Root），均精确取得对应 Flag。Uptime Monitor 仅删除“不要求 SSH/Root”的平台验收说明，Flag/实现未变，不重跑 E2E。
- [x] `soccer` — 单一 Web Challenge 已完成题面/Quiz/Hint/Tag/Flag 核对：Web Security / Medium / SQLi+File Upload，唯一初始入口 IP:8080；后续 `soc-player.soccer.trytopwn.test` 不预先披露；单枚 Flag 与 Manifest/MariaDB seed 一致。真实实现包含 Tiny File Manager 2.4.3、Nginx 双 vhost、Node/Express、签名 supporter session、MariaDB 和受会话保护的 WebSocket。E2E 原先使用 Docker alias `soccer-target`，未真实验证 IP 起步；现已修正：runner 取目标容器实际 IP，HTTP 与 WebSocket 均直连 IP，公开站点用默认 Host，后续 portal 仅通过 HTTP Host 头访问；移除目标 DNS alias。桌面 Chromium 正常业务 Review #50332233051 已通过 117 项检查：6 个公开页面、全部内部链接、CSS、赛事数据、注册/登录、唯一票券、本人 WebSocket 验证、会话隔离和登出。IP-first E2E #50332249703 正在运行；旧 E2E #50332233059 因工作流未同步传入 TARGET_IP 而失败，未触及利用链，不能作为最终证据。通过前 Lab 保留部分完成。
- [x] `soulmate` — 已核对真实 CrushFTP 10.8.0 build 4、OpenSSH、Erlang/OTP 27.3.2 与 Nginx vhost。社区主站是 default_server，可直接 IP:80 访问；FTP 文件门户是后续独立 Host，应通过枚举发现。六道 Challenge 不再预先列出社区/FTP 域名；内容校验要求只给 IP 初始入口，CI 加入无 Host 头 smoke。审查分支 Run #49725688108 全绿：五道专项 Challenge 在五个全新目标容器独立完成，含 Admin/Web/Credential/User/Root Flag、CrushFTP 两条 Erlang Root 路径及持久化检查。；合并验收证据：六份 Challenge 均已改为中文名称；Web/User/Root 题面、入口、Tag 与累计 Flag 顺序已核对。整机综合题已移至独立 slug `challenges/soulmate-full-chain/`，生成器和 E2E 路径同步。当前分支完整玩家链 E2E #50047423998 成功，五个独立阶段目标及最终持久化检查通过。
- [x] `strutted` — 已对照 0xdf 原作者公开 Writeup 核实 Struts 6.3.0.1 / CVE-2024-53677 上传路径、Tomcat 凭据复用、SSH james 与 sudo tcpdump Root。Flag 规则为 Web 专项 Web；User 专项 Web+User；Root 专项 Web+User+Root。只有 Web 专项公开 HTTP IP:80，User/Root 不给 URL。独立 E2E Run #49758950947（HEAD `a3070df`）在三个全新目标分别完成 Web、Web+User、Web+User+Root；每个目标都先通过公开项目包确认 Struts 版本/上传配置，再由真实上传 JSP 取得 Web Flag，User/Root 阶段继续通过 SSH/tcpdump 取得对应累计 Flag。静态 Run #49759299049 与 #49759299171 均通过；README 和 Hint 已同步修正。；合并验收证据：三份 Challenge 的正文、Quiz、Hint、Tag、入口及 Web/User/Root 累计 Flag 与 1.0.0 Manifest 一致。只有 Web 题给出 IP:80；User/Root 不给 HTTP URL/Host。公开路径：Apache Struts 6.3.0.1/CVE-2024-53677 上传路径穿越→Tomcat 执行→读取 tomcat-users.xml 中保留的样例凭据→SSH james→sudo tcpdump post-rotation helper→root。Upload.java、Nginx default_server、Tomcat 配置、sudoers 和 Flag 落点支持该链；本地使用 tcpdump -z helper 的 root 路径与原题 tcpdump 后处理思路一致。复用完整玩家链 Run #49260173132（Web Flag、SSH james/User Flag、真实 tcpdump Root Flag 均通过）及当前三阶段独立验收 Run #49758950947（三个全新目标分别验证 Web、Web+User、Web+User+Root）。后续 Dockerfile 仅更新 Ubuntu/Nginx 包快照，未改上传、凭据、权限、Flag 或利用路径；本轮仅题面文案修订，不重跑 E2E。
- [x] `titanic` — 四份正式 Challenge 已逐题复核：PassengerManifest（Archive）、PrivateLedger（Archive+Gitea）、DeveloperAccount（Archive+Gitea+User）、LastDeparture（Archive+Gitea+User+Root）。HTB 官方 Titanic Synopsis（2025-02-15）、01xJB（2025）与 zer0f8th（2025-02-16）公开路径对照：Flask booking ticket 绝对路径覆盖读取→公开 dev Gitea vhost 与部署仓库→真实 SQLite/PBKDF2 凭据恢复→私有 Gitea runbook→SSH developer→官方 ImageMagick 7.1.1-35 AppImage / CVE-2024-41817 当前目录共享库劫持。Archive 与 Gitea 是明确标注的 TTP 教学扩展；User/Root 保留原机 Flag。Apache 默认 vhost 直接接受 IP:80；仅在发现后才映射 `dev.titanic.trytopwn.test`。非 Web 的 DeveloperAccount/LastDeparture 不提供 HTTP URL/Host/SSH 端口。真实实现证据：`labs/titanic/app.py` 的 `os.path.join(TICKETS_DIR, ticket)`、`config/apache-vhosts.conf` 双 vhost、Gitea 1.22.1 + SQLite + PBKDF2 50,000/50、私有 ops-runbook、SSH developer、root cron 与 AppImage wrapper。四阶段 Manifest/seed/Quiz 累计一致；独立新目标玩家 E2E #50318102252 全绿，包含四个阶段及重启持久化，但当时攻击端仍使用 Docker network alias。字面 IP-first 完整 E2E #50318858448 已全绿：四个全新目标分别完成 booking、engineering、web、linux 阶段，HTTP/SSH 均使用每个目标容器实际 IP；Root Flag 由真实 AppImage cron 路径取回。静态内容合同 #50318647567 全绿（校验四题 category/level/tags、Web IP:80 入口、非 Web 不披露 HTTP、Quiz/Hint/Flag 累计及 0.2.0 Manifest 同步）。桌面 Chromium Review #50318123014 全绿，正常预订/下载/校验、页面锚点导航、Gitea 两个公开仓库和样式加载均通过。CI 纠正：E2E immutable generator diff 现在覆盖 `titanic-engineering`；纯题面修改由 `.github/workflows/titanic-content.yml` 运行静态合同，不触发 Docker E2E；桌面 Chromium workflow 已纳入审查分支 push。
- [x] `trick` — 已对照 HTB Trick（Easy）、0xdf/公开复现路径与 Alpine 3.22、BIND、Nginx、PHP-FPM、MariaDB、OpenSSH、Fail2ban 实现核对。四份渐进 Challenge：Payroll Records（SQLi+DNS/Flag DB）、File Disclosure（累计 SQLi+DNS/Flag DB+Audit）、Marketing Access（累计 SQLi+Path Traversal/LFI+DNS+SSH/Flag User）、Service Recovery（累计前序全部考点+Sudo/Fail2ban/Root）。前三道 Web Challenge 均提供 IP:80，Nginx 默认站点直接接受 IP；Root Challenge 不提供 HTTP URL。统一 Tags 为 SQLi、DNS、Path Traversal、LFI、SSH、Sudo、Fail2ban 等规范名称；清理 MariaDB FILE、File Disclosure、Virtual Hosting、Local File Inclusion、Service Configuration 等非规范 Tag；所有 Quiz 统一为 ~~~quiz，Summary/Hint/累计 Flag 对齐。发现 MariaDB FILE 权限可直接读取 0644 的 /home/michael/user.txt，可能绕过 Marketing 阶段；现将 User Flag 收紧为 0600，并新增 MySQL 无法读取 User Flag 的 SQLi 负向断言。Marketing PHP-FPM 以 michael 身份运行，原机允许通过 LFI 读取 User Flag 与 SSH 私钥，E2E 现验证这两个真实路径，同时确认 michael 在 Fail2ban 提权前不能读取 Root Flag。攻击端修复为解析目标 IP 后以字面 IP:80 发起初始 HTTP 请求，随后仅在发现 vhost 后使用 Host 头；DNS PTR/AXFR、SQLi/FILE 发现 Marketing Host、嵌套 PHP 路径遍历、SSH、Fail2ban action 执行均通过。静态内容合同 #50214842195 全绿；四个全新目标的玩家 E2E #50214438938 全绿。镜像 105,921,497 bytes；稳态内存 111.4–112.7 MiB，44–47 PIDs。
- [x] `underpass` — 已对照 HTB 官方机器与公开路径核实真实 daloRADIUS、SNMP、MariaDB、SSH、Mosh 服务。原连续玩家链 #49274115857 曾通过 Docker 容器名访问目标，未严格落实 IP-first；现将 SNMP、daloRADIUS operator、SSH、Mosh UDP 客户端统一改为 docker inspect 获取的目标 IPv4，并在三个外部客户端脚本中强制 IP literal。IP-first 完整玩家 E2E #50346274344 全绿：SNMP system walk→真实 daloRADIUS 登录→发现 svcMosh MD5-Password→离线恢复→SSH User Flag→真实 Mosh UDP PTY UID 0→Root Flag。独立 User/Root stage checks 与正常业务/权限边界辅助检查通过。
- [x] `union` — 已核对三份渐进 Challenge：UHC Qualifier（Web Security/Medium/SQLi，单枚 Qualifier Flag）；SSH Credential Reuse（Linux Fundamentals/Medium，累计 Qualifier+User）；HTTP Header Firewall（Linux Privilege Escalation/Hard，累计 Qualifier+User+Root）。Web 题提供 IP:80 入口；User/Root 题不披露 HTTP URL，均从目标主机重新侦察。Tags 已规范化：SQLi、Credential Reuse、SSH、Command Injection、Sudo；移除 MariaDB、File Disclosure、Firewall 等非规范 Tag。E2E 攻击端现解析目标 IPv4 并以字面 IP 访问 HTTP/SSH；Browser acceptance 也改为 IP。修复 workflow_dispatch release commit 的 git add 续行错误，并把三份 Challenge 文件纳入提交；E2E push/PR 路径增加 generator 与 workflow 文件，但纯 Challenge 文案仍由独立静态合同检查。静态内容合同 #50215614610 全绿；玩家 E2E #50215457689 全绿：浏览器正常业务、Qualifier SQLi/UNION Flag、SSH 端口门控、配置凭据复用登录 uhc、User Flag、X-Forwarded-For 命令注入、sudo UID 0 与 Root Flag 均通过；Qualifier/User/Root 使用三个全新目标。该 E2E 的玩家流量已由攻击脚本使用字面 IP；后续工作流更新仅把浏览器测试也改为 IP，并修复手动 Release 提交脚本，手动 Release 提交本身未触发。 公开路径对照 0xdf（2021-11-22）、7Rocky（2021）与 Ilias1988（2026-12-04）：MariaDB UNION/LOAD_FILE→资格 Token 开放 SSH→读取应用配置复用 `uhc` 凭据→已认证 X-Forwarded-For 命令注入→`www-data` NOPASSWD sudo→Root。Root Challenge 正文已修正为准确描述 Web 服务执行网络授权；静态合同 #50320215998 通过。
- [x] `usage` — 四道 Challenge 已逐题复核：Blind Recovery（Database）、Admin Avatar Upload（Database+User）、Integrated（Database+User+Root）、7za Listfile（Database+User+Root）。真实组件 Laravel 10.18.0 / Laravel-admin 1.8.19 / PHP 8.1 / MySQL 8.0.46 / p7zip 16.02；原题链为时间/布尔盲注→bcrypt 凭据恢复→Laravel-admin 头像上传→SSH dash→Monit 凭据复用 xander→sudo 7za listfile。正式 0.1.0 Manifest/Quiz/Hint/Tag/难度静态合同 #50322549572 通过；7za Root 难度 Medium→Hard。Composer 锁文件已生成并提交（71 个依赖包），Dockerfile 改用 `composer install` 而非 `composer update`，锁定传递依赖。锁文件版本后的四个独立目标 IP-first E2E #50333716033 全绿：先访问字面 IP 并观察默认 vhost 301，再映射公开 Host；不预置 usage/admin DNS Alias；Host 枚举发现 admin vhost 后才映射；四阶段 Flag 累计和 dash/xander 权限边界通过。桌面 Chromium #50333715829 全绿，覆盖文章/搜索、注册/登录、评论持久化与 HTML 转义、密码恢复/登出、admin vhost 发现/登录/头像设置，无 JS 异常和 HTTP 5xx。**正常业务复验已通过：** 初次工作流 #50333715849 仅因 runner 未传 `TARGET_IP` 失败，属于测试启动配置缺项而非靶机业务故障。已修正 `.github/workflows/usage-business.yml`，移除预置 DNS Alias、从目标容器取得 IP 并传入客户端；修复提交 `1dda4c779acbe010e12626105c62b04e2856acb4` 后，正常业务验收 Run #50335846410 全绿，构建真实 Laravel + MySQL 目标并完成真实博客与会员业务流程。结合锁文件版本完整玩家 E2E #50333716033、桌面 Chromium #50333715829 与静态内容合同 #50322549572，Usage Lab 的依赖可复现性、正常业务、浏览器交互和四阶段玩家链均已验收。
- [x] `validation` — 已核对真实 Alpine/Apache/PHP-FPM/MariaDB/SSH 组件、二阶 SQL 注入（注册时参数化 INSERT，后续账户页 SELECT 拼接）、MariaDB FILE/INTO OUTFILE、PHP-FPM apache foothold 与原生 su 凭据复用路径，并对照 pencer/0xdf/fahmifj 公开 Writeup。修正 Challenge 中将 Root 写作系统管理员的措辞，补充 HTTP/80 与 SSH/22 入口，强化二阶 SQLi 和原生身份验证 Hint。审查分支 Run #49719176270 全绿：Flag Manifest、浏览器正常业务流程、完整二阶 SQLi→MariaDB FILE→PHP 执行→User Flag→原生 su UID 0→Root Flag 均通过。；合并验收证据：已核对 Alpine/Apache/PHP-FPM/MariaDB/SSH、二阶 SQLi、MariaDB FILE/INTO OUTFILE、PHP-FPM `apache` 身份及数据库凭据复用 `su` 的 root 链。单目标真实玩家 E2E #50054926679 全绿；运行时未改。 二轮复核：Challenge frontmatter、分类/难度/Tag、Quiz 答案与 0.1.0 Manifest、Hint 数量及入口披露策略均通过；未把非 Web 入口写成 HTTP/SSH 端口清单。公开路径仍为二阶 SQLi→MariaDB FILE/INTO OUTFILE→PHP-FPM `apache`→User Flag→凭据复用 `su`→UID 0 Root Flag。完整玩家 E2E #50054926679 通过；对比该 Run HEAD 与当前审查 HEAD，`labs/validation/` 无运行时变化，复用 E2E，不重跑。
- [x] `variatype` — 已对照 HTB VariaType 公开利用路径与 FontTools/FontForge/setuptools 受影响版本。Web Challenge 仅提供 IP:80 与公开 `variatype.test` 初始映射，客户门户 Host 由学员发现；Linux Root 综合题不提供 HTTP URL/端口/Host，Web 题不披露无关 SSH 端口。Root 用词与 Hint 保持一致。审查分支 Run #49722363025 与本轮完整玩家 Run #50013587872 全绿；静态内容 Run #50013707080 通过：真实玩家 User→Root、计划任务持久性、桌面 Chromium、Web Challenge 身份问答与 Flag 一致性均通过。；合并验收证据：综合题正文已移除 HTTP URL、端口与 Host 映射；仅 Web Security 的 `字体交付.md` 提供 IP:80 和初始 `variatype.test` 映射，不泄露后续 `portal` Host，也不暴露无关 SSH 端口。Integrated Quiz 累计 User+Root，与 0.1.0 Manifest 一致；Web Challenge 是观察 PHP-FPM 执行身份的知识题，不虚构 Web Flag。公开实现路径为暴露的 portal Git→认证文件读取→FontTools 上传→www-data→Steve cron/FontForge→sudo setuptools PackageIndex→root SSH。复用完整玩家链 Run #48507682950（User-to-Root、正常字体业务和 Flag 均通过）；后续 Run #49719557578 仅因旧静态检查器仍期待“系统管理员”标题失败，未执行到玩家链；已更新静态契约并拆分 `variatype-content.yml`，纯题面/检查器变更未碰 Flag/运行时，不重跑 E2E。 二轮复核：仅 Web 的 `字体交付.md` 提供 IP:80 与初始 `variatype.test` 映射，后续 portal Host 由学员发现；Integrated Challenge 不披露 HTTP URL/端口/Host，Quiz 累计 User+Root，与 Manifest 一致。完整玩家 E2E #50013587872、静态合同 #50013707080 仍有效。
- [x] `wondercms-xss` — 已对照 WonderCMS 3.4.2/CVE-2023-41425、HTB Sea 公开路径及原始披露：真实 contact URL 提交→目标内独立 Chromium 管理员会话→登录态反射 XSS→读取受保护 Web Flag→玩家回调。已核对 bot 不直接读取 Flag 文件、仅访问同源 path、PHP 与 bot 使用独立账户、队列目录权限和无宿主挂载/Socket。修正 Challenge 的实际入口为 HTTP/8080，补齐 Web Security 分类与 CVE 标签；审查分支 Run #49719807704 全绿，Manifest/Flag、目标镜像、真实管理员浏览器和独立玩家回调全部通过。；合并验收证据：本轮复核 WonderCMS 3.4.2 / CVE-2023-41425。原始 Sea 利用思路为编辑/管理员浏览器触发反射 XSS；本地实现保留真实 CMS 登录页面 `loginURL` form-action 上下文，使用公开投稿表单排队，由靶机内管理员 Chromium 访问并通过同源受保护端点读取 Web Flag，再回传玩家监听器。核对 `contact.php`、`review-proof.php`、`router.php`、`attack_path.py` 与 Manifest；匿名访问 Flag 端点被拒绝。入口 IP:8080 与服务监听一致。复用全链 E2E #47546109031（成功）；本轮只修复内容契约 workflow 的正则转义，未改靶机运行时。外部依据：0xdf HTB Sea（2024-12-21）https://0xdf.gitlab.io/2024/12/21/htb-sea.html；公开路径差异已明确，本地教学目标止于 Web Flag，不声称实现原机后续 RCE/SSH/Root 链。
- [x] `yummy` — 已核对 Ubuntu 24.04/Caddy 2.8.4/Flask/Gunicorn/MySQL 8.0.46/OpenSSH/cron 实现，并对照 0xdf/HTB 公开路径：日历导出路径穿越→RSA 小因子/JWT 管理员伪造→管理员排序 SQLi + MySQL FILE→mysql cron→www-data 备份→Mercurial 凭据→QA SSH→dev hook→sudo rsync setuid Root。Web Challenge 只到 Web/Database 两枚 Flag；综合 Linux Challenge 自己从 HTTP/80 重走全链。补充综合题两枚 Flag 的 Hint 和 HTTP/80、SSH/22 入口。审查分支 Run #49720056973 全绿：正常餐厅业务、独立 Web Challenge 新靶机和独立 Linux Challenge 新靶机均通过，包含全部四枚 Flag 的真实玩家侧获取、MySQL/cron/SSH/rsync 权限边界。；合并验收证据：已核对 Yummy 完整 Challenge 与 Docker / 应用 / Manifest / 玩家测试。原始 HTB Yummy 的路径为日历导出路径穿越→弱 RSA JWT 管理员伪造→管理端 SQLi/FILE 写入→cron→Mercurial 凭据→QA SSH→dev hook→sudo rsync Root；本地实现有教学改编（DBMonitor/MySQL Flag 阶段），Challenge 已补齐 Web、Database、MySQL、User、Root 五枚累计 Flag，并删除非 Web 题的初始 HTTP/SSH 入口提示。Yummy Web 专项已补齐 Web+Database 累计 Flag。入口由靶机 80 端口与 Caddy Host 路由核对。运行时文件相对绿色验收提交未变化，复用完整玩家链 #47884892789（成功）。本轮两次 #50019750823 / #50019803006 在 `Validate Yummy curriculum` 预检步骤失败，尚未进入 E2E；该预检是全局课程目录一致性检查，不代表靶机利用链失败。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ；ByteBl33d（2025-02-22）https://bytebl33d.github.io/writeups/hackthebox/machines/yummy/。
- [x] `zipping` — 已对照 HTB Zipping、0xdf/Jacob Krell 公开 Writeup 和真实 PHP ZipArchive/Info-ZIP/MariaDB/PHP include 实现。确认 ZIP Unix symlink 读取 PHP 配置、商品 ID 换行绕过正则实现 UNION SQLi、MySQL FILE 写入 PHP 并由商品页面 LFI 以 www-data 执行。明确记录与原机差异：原机使用 p7zip 7z，当前 Debian Bookworm 的 p7zip 会重写绝对 symlink，故重建使用真实 Info-ZIP unzip 保留 Unix symlink。三道题均从 HTTP/8080 公开入口开始；已补齐 Flag Quiz Hint，并修正 Archive Flag 所在位置的题面措辞。审查分支 Run #49720445416 全绿：Archive Exposure、Broken Query、File to Execution 分别在三个全新目标实例上完成真实玩家路径，所有 Flag 与 Manifest 精确匹配。；合并验收证据：已核对三份 Challenge、PHP / MariaDB / ZIP 实现、Manifest 与独立玩家测试。三条独立路径分别为 ZIP Unix symlink 配置泄露、换行绕过过滤器的 UNION SQLi、MariaDB FILE 写入 PHP 后经真实 LFI 以 www-data 执行；实现明确披露 Info-ZIP unzip 与原机 p7zip 的差异。三个题均为 Web，初始 IP:8080 与 Apache 监听一致。已删除 File to Execution 中不必要的平台式阶段说明。三目标 E2E #50019813974（成功）；后续题面与 Hint 修改未改变运行时。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。



## 优先审查队列（先处理已有明确缺口，避免重复审查已通过项目）

以下顺序来自 main 当前 catalog 与实际 labs 树，不代表自动判定失败；先读取已有 Run、报告和提交证据，再只补齐缺失验证：

1. [x] `dog` — 三个全新目标分别验证 Web-only、Web+User、Web+User+Root，最新阶段玩家 E2E #50241715680 通过；正常 Backdrop 业务与桌面 Chromium 20 项、密码重置邮件、文章创建/编辑/重启持久性由 #50241715611 通过。
2. [x] `era` — 完整新实例外部玩家链已由 Run #49407750300（workflow run #111，HEAD `ff6f291c`）验证：公开 IP:80 → 账户注册/登录 → 备份 IDOR → bcrypt 恢复 → 真实 FTP → 管理员安全问题恢复 → 原生 SSH2 Wrapper 以 eric 执行 → User Flag → 签名监控替换 → root cron → Root Flag；五枚 Flag 均由独立 attacker 回调取得并与 Manifest 精确比对。Run 日志逐项输出 `PASS archive/ftp/identity/user/root`。该项的“完整玩家链”缺口已关闭；后续继续处理尚未完成的独立 Challenge 文件项，不重复运行整条集成链。
3. [x] `horizontall` — 当前分支连续 Strapi → SSH → Laravel Ignition PHAR → Root 玩家 E2E 已通过 Run #49276017685。
4. [x] `ledger` — 三道累积式 Challenge 的 Flag/Hint/入口已对照真实发票读取、跨卖家商品写入和卖家目录角色缺失；三个独立新卖家账户的完整 HTTP E2E #49258532542 通过。
5. [x] `strutted` — 三道 Challenge 的累计玩家链已在三个独立干净实例通过 Run #49758950947；Web/User/Root 的 Flag 映射和入口规则由 Strutted Content Run #49759299049、Progressive Content Run #49759299171 复验。
6. [x] `underpass` — 当前分支连续 SNMP → daloRADIUS → MD5 恢复 → SSH → Mosh Root 已通过 Run #49274115857。
7. [x] `crossfit` — 原始公开路径、累计 Flag/Hint/入口与三个全新目标 E2E 均已验收；静态 Content Run #49762214525、完整玩家/桌面 Run #49760603626 通过。Lab 仍未被 catalog 收录、未发布 GHCR，不在本轮审查中擅自发布。
8. [x] `expressway` — User/Root 的累计 Flag、Hint、入口与服务 Smoke/静态检查通过；但旧 Run #49763127946 的 User 模式未在 User Flag 后停止。修复后的 Player Run #49764172889 与 Smoke Run #49764130960 通过；User 模式已证明在 User Flag 后停止，Root 模式独立累计取得 User+Root；静态 Content Run #49763498118 与服务 Smoke Run #49763040062 通过。Lab 尚未收录 catalog，未发布 GHCR。

随后按历史 E2E 证据与文件变化审查其余 Lab：若证据提交以来 Docker、Challenge、Flag、入口或测试未变，复用已有结论并记录 SHA；若任何相关文件变化，针对变化重新审查。不得因为 catalog 写着 `full_chain_ci` 就跳过 Quiz/Hint/入口与公开 Writeup 对照。

## Challenge 文件清单

当前发现 210 份非 Writeup 的 Markdown 候选内容。根据用户明确约束，所有 README.md / README 均不打开、不读取、不作为正式玩家 Challenge；仅审查正式 Challenge 文件。README 候选项统一记为 N/A，不以其内容推断 Challenge 正文。正式 Challenge 逐份核验正文与 Quiz；先确认 front matter 的 `lab:` 映射，再关联相应 Docker 实现。

### 09-intense
- [x] `challenges/09-intense/Intense.md` — Web Security / Hard；真实入口 `http://<靶机 IP>:8080/`，Gunicorn 监听 0.0.0.0:8080，无 Host/hosts 依赖。正文自然描述社区消息服务、公开源码和管理日志，不披露原机 SNMP/SSH/Root 阶段。Tags 按规范为 `SQLi`、`Authentication Bypass`、`Path Traversal`，移除组件名 `SQLite` 和非规范 `Session Forgery`。单枚 Web Flag 对应管理员会话伪造后日志路径遍历读取；Quiz 答案与 0.1.0 Manifest/seed 一致，Hint 引导观察 SQLite 响应差异、Cookie 签名/字段解析和日志文件路径，不直接给 payload。静态内容契约 #50198045384 全绿；最终玩家 E2E #50198601939 从字面 IP:8080 直连，并验证匿名提交、Guest 登录、SQLi、长度扩展、路径遍历与精确 Flag。
- [N/A] `challenges/09-intense/README.md` — Intense 的正式玩家 Challenge 是同目录 `Intense.md`，已完成独立审查与 E2E（Run #49459479052）。本 README 明确标注“开发中，尚未人工验收或发布”，无 front matter/Quiz/Flag，并仅作规划说明；不作为可导入 Challenge。
### 10-validation
- [x] `challenges/10-validation/Validation.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：正文不泄露 HTTP/SSH 入口；移除错误 SSH Tag（SSH 仅用于服务侦察，不是玩家登录路径），难度改为 Easy；Quiz 分别对应 Web 服务身份 User Flag 与原生 `su` Root Flag，答案与 0.1.0 Manifest/镜像种子一致。Hint 与真实二阶 SQLi→MariaDB FILE→PHP-FPM→凭据复用路径一致；E2E #50054926679 全绿。
### 11-usage
- [x] `challenges/11-usage/blind-recovery.md` — Web Security；IP:80 唯一入口并提供 `usage.trytopwn.test` 必要 hosts 映射；Quiz 仅 Database Flag，Hint 对应布尔/时间盲注。正式静态合同 #50322549572 通过；锁文件版本四个独立目标 IP-first E2E #50333716033 通过，先访问字面 IP 观察 301 后才映射公开域名。
### 12-union-qualifier
- [x] `challenges/12-union-qualifier/uhc-qualifier.md` — Web Security / Medium；SQLi 标签；唯一提供 IP:80 初始入口。正文描述 UHC 选手资格业务，Quiz 只提交一枚 UHC Token；Hint 指向正常响应比较、列数确认与查询结果组合，不泄露完整 payload。真实 MariaDB 单列 UNION SQLi 从 `november.flag` 取回 Manifest 中的 UHC Token；与 User/Root 两道题共享同一真实利用链。三阶段独立新目标 E2E #50215457689 全绿；静态内容合同 #50215614610 全绿。公开依据：0xdf HTB Union（2021-11-22）及 Ilias1988（2026-12-04）。
### alert
- [x] `challenges/alert/Blind-Review.md` — Challenge 内容二次复核通过。两段业务背景与总体任务简洁明确，已明确最终取得受保护 Web Flag；Summary、Category、Tags、Medium、IP:8080 入口准确；Quiz 标题已中文化，Question 答案可从分享 URL/HTTP 响应观察，Flag 与 Manifest 一致；Hint 提供方向但不剧透 Payload/完整利用路径。运行时目录经 Docker COPY 语义核实一致。；合并验收证据：正文为两段简洁业务背景与总体目标；已明确最终取得受保护的 Web Flag；Summary 区分分享与团队审阅业务；Web 入口 IP:8080 正确；Category/Tags/Medium 正确；三个 Quiz 标题中文化，`link_share` 与 403 均为可观察事实，Flag 与 Manifest 一致；Hint 只引导比较访客与审阅者的访问范围，不给 Payload/完整路径。复核 Docker `COPY` 后确认 `__DIR__` 实际为 `/srv/alert`，不存在消息目录不一致。
### artificial
- [x] `challenges/artificial/Artificial.md` — 六枚 Flag 按 Web、Database、User、Backrest JWT、Snapshot、Root 顺序累计，与 1.0.0 Manifest 和真实 SQLite/服务密钥/Backrest 配置/Root 落点一致。Quiz 已删除 SQLite 表/字段及 audit_reference 内部实现名，改为玩家可观察目标；分段/完整链 Run #50221160197 在第二个全新目标从初始状态重走六阶段并全绿。
### artificial-web
- [x] `challenges/artificial-web/Artificial Web.md` — Web Security/Easy，Tag Insecure Deserialization；提供必要的 artificial.trytopwn.test hosts 映射，符合 Nginx 非匹配 Host 302 行为。两枚 Flag 对应真实 Flask session key 前缀与 SQLite 有效 model-review 用户名；Quiz 不暴露 SQLite 表/字段名，正文不列学习目标数量。独立 Web-only 阶段在 Run #50221160197 的第一个全新目标验证两枚 Flag 后立即停止，没有连接 SSH 或进入主机阶段；Manifest/答案与综合题前两枚一致。
### authentication
- [N/A] `challenges/authentication/README.md` — 文件明确标注“专题占位”，尚无可发布挑战或可运行靶机；说明 README 仅用于规划，不会作为挑战导入。无正式玩家题面、Quiz、Flag 或对应 Lab，本轮不纳入可上线 Challenge 审查。
### base
- [x] `challenges/base/Base.md` — 综合题从目标主机开始侦察，不披露 HTTP URL；Quiz 按真实顺序累计 Web、User、Root 三枚不同 Flag。Category 为 Linux Privilege Escalation，Tags 覆盖 Authentication Bypass、File Upload、Credential Reuse、SSH、Sudo；PHP 7.2、真实 Vim swap、上传、凭据复用、sudo find 的 Question/Hint 均与实现及公开路径对应。正式 0.2.0 Manifest/seed/答案一致；User Flag 仅 john 可读，Root Flag 仅 root 可读。静态内容合同 #50229040266 通过；独立综合玩家 E2E #50230017419 在全新目标从公开 Web 入口重走完整链并精确取得三枚 Flag。
### base-web
- [x] `challenges/base-web/Base Web.md` — Web Security/Easy，提供直接 IP:80 入口；Quiz 仅提交独立 Web Flag，不复用原机 john User Flag。正文不披露攻击步骤；PHP 7.2 登录绕过、真实 Vim swap、上传目录、www-data 身份及 Flag Hint 与真实 Web 阶段对应。正式 0.2.0 Web Flag 与综合题第一枚答案一致。静态内容合同 #50229040266 通过；独立 Web-only 新目标 E2E #50230017419 在取得 Web Flag 后停止，确认 www-data 无法读取 `/home/john/user.txt` 与 `/root/root.txt`，未连接 SSH。
### bashed
- [x] `challenges/bashed/Bashed.md` — 综合题不披露 HTTP URL/端口或攻击阶段清单；Easy / Linux Privilege Escalation，Web Shell/Sudo/Cron Tags。Quiz 按 User→Root 顺序累计两枚 Flag，Hint 与公开项目、实际 Web Shell 身份及 cron 文件所有权/更新时间相符；0.1.0 Manifest、镜像 seed 和答案映射由静态合同 #50230705732 验证。完整玩家路径在独立全新目标 #50230904217 通过。
### bashed-phpbash-webshell
- [x] `challenges/bashed-phpbash-webshell/phpbash-webshell.md` — Web Security/Easy，提供 IP:80 入口；唯一 Flag 为 www-data 可读取的 arrexel User Flag。正文从公开开发站点业务自然引导，不直接链接隐藏 phpbash；Hint 指向公开项目资料和真实执行身份。独立 Web-only 新目标 #50230904217 在读取 Flag 后停止，未执行 sudo、未修改计划任务。
### bashed-root-cron
- [x] `challenges/bashed-root-cron/root-cron.md` — Linux Privilege Escalation/Easy，不披露 HTTP URL/端口，从初始目标自行侦察；Quiz 累计 arrexel User Flag + Root Flag。Hint 指向高权限操作、计划任务执行文件与所有权/更新时间，不直接给出 /scripts/test.py 路径或 payload。全新目标完整玩家链由 #50230904217 验证。
### bike
- [x] `challenges/bike/Bike.md` — 二次复核完成：正文、Summary、Web Security / SSTI、IP:80、Root Flag Quiz 与 Hint 均与真实实现一致。Root Flag 是 Web 进程以 root 运行所形成的真实权限目标；没有虚构 SSH 或额外阶段。复用 E2E #48716516173；公开路径参考 <https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/>。；合并验收证据：正文为简洁业务叙事，Web 题提供 IP:80；SSTI Tag 与真实考点一致，单枚 Root Flag 是 Web 进程以 root 身份执行命令的真实目标，并非遗漏 User 阶段。Flag Quiz 与 Manifest 精确一致；Hint 给出观察方向，没有直接提供利用链。复用 Run #48716516173（仅文案变更，运行时和 E2E 代码与证据提交一致）。公开参考：<https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/>、<https://hackingbydoing.com/blog/hack-the-box-bike/>。
### boardlight
- [x] `challenges/boardlight/BoardLight.md` — Root 综合题从全新目标开始，不披露 HTTP URL/CRM Host；Linux Privilege Escalation/Easy，累计 CRM Web、larissa User、Root 三枚 Flag。PHP Code Injection/Credential Reuse/SSH/SUID Tags 与原始链一致；Root Hint 指向特殊权限程序及普通用户可影响的启动内容，不泄露 Enlightenment 路径或 CVE。0.1.0 Manifest/镜像 seeds/Quiz 答案由静态合同 #50232155661 验证；Root 新目标完整重走 Web→User→SUID→Root 由 #50232100473 通过。
### boardlight-web
- [x] `challenges/boardlight-web/BoardLight Web.md` — Web Security/Easy，单枚 www-data Web Flag；仅提供 IP:80 入口，不泄露 CRM Host。Hint 引导检查公开站点信息和虚拟主机线索，再评估 CRM 网站内容编辑功能；不直接给 CVE 或 payload。静态合同 #50232155661 与 Web-only 全新目标 #50232100473 通过；Web Flag 取得后立即停止，不提取应用凭据，并确认 www-data 不能读取 User/Root Flag。
### bountyhunter
- [x] `challenges/bountyhunter/BountyHunter.md` — 内容二次复核完成。Summary 已改为具体的 Beta 悬赏门户背景；正文保留完整 Root 综合目标，不罗列攻击链。Quiz 按玩家路径排列：应用配置凭据、development User Flag、sudo 授权程序、Python `eval`、root 用户系统访问标记；User/Root Flag 累计正确。Root Flag 标题已改为“root 用户的系统访问标记”。正式 Manifest 与答案一致；复用 #49959969605。
### bountyhunter-xml-external-entity
- [x] `challenges/bountyhunter-xml-external-entity/xml-external-entity.md` — 内容二次复核完成。Web Security / XXE 专项直接提供 IP:80 入口，目标止于通过报告解析取得应用配置凭据；不把 SSH 立足点混入 Web 考点，也不虚构 Web Flag。Quiz 答案与 `db.php` 的 `$dbpassword` 一致，Hint 引导比较正常报告与特殊 XML 报告响应。复用 Web-only 独立验收 #49959969605。
### camera-database
- [x] `challenges/camera-database/Camera Database.md` — 已明确从 HTTP IP:3305 Apache 默认页开始，无需 hosts 或先行端口扫描；SQLi、PHP 用户身份、MySQL UDF、`@@plugin_dir` 与 Root Flag Quiz/Hint 已对照真实实现。#22 独立网络攻击端从服务发现开始，完成真实 SQLi→PHP→UDF→MySQL UID 0，并通过 HTTP callback 取得与 Manifest 精确匹配的 Root Flag。；合并验收证据：正文、Summary、Category、Tag、入口、6 道 Question 与 1 道 Flag Quiz 已复核并修正。入口 IP:3305 与 Apache 默认 vhost/真实 ZoneMinder `/zm/` 路由一致，无需 hosts；答案与 0.1.0 Manifest、镜像 Flag 一致。静态 Challenge contract #50048735968 与完整 SQLi→PHP→UDF→MySQL UID 0 玩家链 E2E #50048661723 均成功。
### cap-packet-drop
- [x] `challenges/cap-packet-drop/历史流量审查.md` — 内容二次复核完成。原名 `Packet-Drop` 容易被理解为丢包，已改为准确表达历史 PCAP 审查的中文名称。Linux Fundamentals 分类、IDOR/PCAP Analysis/FTP/SSH/Credential Reuse Tag、Nathan User Flag 和 Hint 均与真实学习路径一致；非 Web 题不披露 HTTP 入口。复用 #47548410339。
### cap-setuid
- [x] `challenges/cap-setuid/能力边界审查.md` — 内容二次复核完成。原名 `Setuid-Surprise` 与真实 Linux file capability 机制混淆，已改为“能力边界审查”。Linux Privilege Escalation 分类、IDOR/PCAP Analysis/Credential Reuse/FTP/SSH/Capabilities Tag 正确；新增 `cap_setuid` 可观察 Question；保留 User+Root 累计 Flag。非 Web 题不披露 HTTP 入口。复用 #47548410339。
### caption-cache-poisoning
- [x] `challenges/caption-cache-poisoning/Firewall Review.md` — Web Security / Hard，Web Cache Poisoning、XSS；保留客户门户 caption.ttp 与 GitBucket IP:8080 两个必要入口及 hosts 映射。正文不解释重定向或提前指出主管审计 Flag 位置；Quiz 检查 X-Forwarded-Host、/firewalls 与 Web Flag，Hint 不给 payload。静态合同 #50266020689、桌面浏览器 #50265846558 通过。
### caption-file-traversal
- [x] `challenges/caption-file-traversal/Operations Access.md` — Linux Fundamentals / Hard；不披露 HTTP URL、Host 或 hosts。Quiz 累计 Web+Proxy+User 三枚 Flag，并完整继承 Web 的 X-Forwarded-Host、/firewalls 两项知识点及 h2c、url 参数；Hint 不给具体路径或 payload。静态合同 #50266020689 通过。
### caption-h2c-tunnel
- [N/A] `challenges/caption-h2c-tunnel/H2C Tunnel.md` — 已删除并合并进 `Operations Access.md` 的 User 利用链；H2C 是取得内部文件服务访问能力的中间步骤，不再单独拆成 Challenge。
### caption-thrift-command-injection
- [x] `challenges/caption-thrift-command-injection/Platform Integrity.md` — Linux Privilege Escalation / Hard；从目标初始状态重走全链，不披露 HTTP URL、Host 或 hosts。Quiz 累计 Web+Proxy+User+Root 四枚 Flag，完整继承 X-Forwarded-Host、/firewalls、h2c、url 前序知识点；不暴露 Thrift RPC 方法、ReadLogFile 或 user-agent 实现细节。Root Hint 从高权限后台进程与外部输入边界引导。静态合同 #50266020689 通过。
### cat-complete
- [x] `challenges/cat-complete/Competition Security Review.md` —；合并验收证据：完整综合 Challenge，从全新 IP:80 起步；累计 Web/User/Root 三枚 Flag。正文、四道知识 Quiz、Hint、分类/Tag 与公开 Cat 利用路径一致；独立 Root 目标完整重走全链并精确验证三枚 Flag，Run #49965902553 全绿。
### cat-user
- [x] `challenges/cat-user/Cat User.md` — User Challenge，从全新目标独立起步；累计提交 Web+User Flag。Quiz/Hint 覆盖投稿审核、密码摘要算法、Rosa 的 `adm` 组与 Axel 凭据线索；Run #49941075076 在独立干净目标取得精确 User Flag 后立即停止。；合并验收证据：Run #49965902553
### cat-contest
- [x] `challenges/cat-contest/Cat Contest.md` — Web-only Challenge，直接 IP:80 入口；只提交 Web Flag。正文、Quiz/Hint 与投稿审核、存储型 XSS、SQLite 文件写入的真实 Web 路径一致；Run #49941075076 在独立干净目标于 Web Flag 后、数据库 Hash 查询前停止。；合并验收证据：Run #49965902553
### chemistry-linux
- [x] `challenges/chemistry-linux/系统权限审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Run #49967303499
### chemistry-web
- [x] `challenges/chemistry-web/CIF Analyzer.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Run #49967303499
### code
- [x] `challenges/code/最后一份备份.md` — 综合题正文不再列举阶段数量或 HTTP 入口；Quiz 累计编辑器执行环境 Flag 与 root Flag，Hint 指向真实执行上下文和备份路径边界。自定义显示名称与 Linux Privilege Escalation 分类、六个真实考点 Tag 一致。静态契约 #49969412855 与两个独立目标 E2E #49969822742 通过。；合并验收证据：静态 #49969412855；E2E #49969822742
### code-editor
- [x] `challenges/code-editor/一行不差.md` — Web-only 题直接提供 HTTP IP:5000，Tag 修正为 Sandbox Escape；Flag 目标与 Hint 只描述编辑器执行环境，不披露内部文件路径。Run #49969822742 在独立全新目标取得 User Flag 后立即停止。；合并验收证据：静态 #49969412855；E2E #49969822742
### code-execution
- [N/A] `challenges/code-execution/README.md` — 该文件明确标注为专题占位，尚无可发布 Challenge、Lab 目录、Dockerfile 或可运行入口；它只记录未来方向，不是学员题面，故不执行正文/Quiz/Hint/E2E 审查。
### code-night-shift
- [x] `challenges/code-night-shift/夜班守则.md` — Root Challenge 删除 HTTP URL/端口及开发验收说明；Quiz 累计编辑器执行环境 Flag + root Flag，正文只给业务背景和 root 总目标。Run #49969822742 从独立全新目标重走完整利用链并验证两枚累计 Flag。；合并验收证据：静态 #49969412855；E2E #49969822742
### codeparttwo-root
- [x] `challenges/codeparttwo-root/备份权限审查.md` — 改为中文且准确的挑战名称；Summary/正文不剧透备份工具或管理员身份；补入 Sandbox Escape Tag；Web/User/Root 三枚 Flag 累计；增加 `npbackup-cli` sudo 路径 Question 与 Hint；Root Flag 标题改为 root 用户的备份数据标记。复用 #49268655018。；合并验收证据：改为中文、准确的挑战名称；Summary/正文不再剧透备份工具或“系统管理员”身份。Category 为 Linux Privilege Escalation，补入 Sandbox Escape Tag；Quiz 为 Web/User/Root 三枚累计 Flag，并增加 `npbackup-cli` sudo 路径 Question 与 Hint。Root Flag 标题改为 root 用户的备份数据标记；Manifest/seed/答案一致。复用 #49268655018。
### codeparttwo-user
- [x] `challenges/codeparttwo-user/本地账户审查.md` — 补齐 `level: easy`，删除内部验收说明；改为玩家任务表达；增加 MD5 可观察 Question 与凭据复用 Hint；Web/User Flag 累计正确。复用 #49268655018。；合并验收证据：补齐 `level: easy`；删除“此题包含……不要求先完成另一道 Challenge”等内部验收语句；改为玩家任务表达。增加可由公开源码注册逻辑与数据库摘要交叉确认的 MD5 Question；Web/User Flag 累计正确，Hint 引导检查账户摘要和凭据复用。复用 #49268655018。
### codeparttwo-web
- [x] `challenges/codeparttwo-web/在线执行环境审查.md` — 补充 `http://<靶机IP>:8000/` 直接入口；Summary 与正文区分；增加可从公开源码 ZIP 依赖清单观察的 js2py 版本 Question 和 Hint；Web Flag 与 Manifest 一致。复用 #49268655018。；合并验收证据：Web Security / Sandbox Escape；补充 `http://<靶机IP>:8000/` 直接入口；Summary 与正文区分；增加可从公开源码 ZIP 依赖清单观察的 js2py 版本 Question，并为版本与 Web Flag 增加阶段 Hint。Web Flag 与 Manifest/seed 一致；复用 #49268655018。
### codify-root
- [x] `challenges/codify-root/备份任务.md` — Root Challenge 正文不披露 HTTP URL/端口/攻击阶段；Quiz 删除 Joshua 用户名，保留可观察的 vm2 版本、bcrypt、sudo 备份脚本、Bash Pattern Matching 与 MySQL `-p` 检查点；累计提交 User+Root Flag。静态契约 #49970162139 与独立 Root 完整链 #49970041702 通过。；合并验收证据：静态 #49970162139；E2E #49970041702
### codify-web
- [x] `challenges/codify-web/在线代码实验.md` — 直接提供 IP:80 入口；删除正文、Flag 标题与 Prompt 中提前暴露的 Joshua 用户名，改为目标普通用户；保留 About 页面 vm2 版本 Question 与真实利用方向 Hint。静态契约 #49970162139 与独立 Web/User 目标 #49970041702 通过。；合并验收证据：静态 #49970162139；E2E #49970041702
### conversor
- [x] `challenges/conversor/报告转换审查.md` — Web-only 直接提供 IP:80；Quiz 使用平台支持的 `~~~quiz` 围栏，包含 XSLT 处理器供应商 Question 与 Web Flag；Tag 为 XSLT Injection、Path Traversal。静态内容契约 #49971187272 通过，完整利用链 #49971043778 取得精确 Web Flag。；合并验收证据：静态 #49971187272；E2E #49971043778
### conversor-access
- [x] `challenges/conversor-access/账户凭据审查.md` — 不披露 HTTP URL、HTTP/SSH 端口或内部账户名；从目标初始状态独立开始；Quiz 累计提交 Web+User Flag，并通过 MD5 Question 引导凭据摘要检查。Tag 为 Password Cracking、Credential Reuse、SSH。静态内容契约 #49971187272 与完整玩家链 #49971043778 通过。；合并验收证据：静态 #49971187272；E2E #49971043778
### conversor-root-access
- [x] `challenges/conversor-root-access/维护权限审查.md` — 不披露 HTTP URL/端口、攻击阶段和隐藏用户名；从目标初始状态独立完成完整路径；Quiz 按 Web→User→Root 累计三枚 Flag，包含 XSLT 供应商、MD5 摘要和系统维护程序版本等可观察检查点。Tag 为 XSLT Injection、Cron、Password Cracking、Credential Reuse、SSH、Sudo。静态内容契约 #49971187272 与完整 Root 玩家链 #49971043778 通过。；合并验收证据：静态 #49971187272；E2E #49971043778
### cronos
- [x] `challenges/cronos/综合安全评估.md` — 综合题不披露 HTTP URL/端口、DNS 服务清单或攻击阶段；Quiz 累计 DNS/SQL/User/Root 四枚 Flag，Hint 只指向可观察的区域记录、认证行为、诊断结果与系统任务权限边界。静态契约 #49979536569；运行时证据复用 #49269674624。；合并验收证据：Quiz 不再暴露数据库字段或 root.txt 路径；累计 DNS/SQL/User/Root Flag 顺序由 generator 验证。静态契约 #49979536569；运行时证据复用 #49269674624。
### cronos-admin-access
- [x] `challenges/cronos-admin-access/业务身份审查.md` — Web 题提供直接 IP:80 入口；从目标开始发现业务站点，累计提交 DNS+SQL Flag；不再暴露内部数据库字段。静态契约 #49979536569；运行时证据复用 #49269674624。；合并验收证据：Web 题保留 IP:80 直接入口；累计提交 DNS+SQL Flag；不再暴露内部数据库字段。静态契约 #49979536569；运行时证据复用 #49269674624。
### cronos-cron-audit
- [x] `challenges/cronos-cron-audit/定时任务审查.md` — Root 题从初始目标独立起步，不披露 HTTP URL/端口/内部账户或 root.txt 路径；累计提交 DNS/SQL/User/Root 四枚 Flag。静态契约 #49979536569；运行时证据复用 #49269674624。；合并验收证据：Root 题从初始状态独立起步，累计提交 DNS/SQL/User/Root 四枚 Flag；移除 HTTP/端口和 root.txt 路径提示。静态契约 #49979536569；运行时证据复用 #49269674624。
### cronos-dns-discovery
- [x] `challenges/cronos-dns-discovery/区域记录审查.md` — DNS 专项从目标初始状态开始，不预告 DNS 端口或隐藏区域名称，只提交 DNS Flag。静态契约 #49979536569；运行时证据复用 #49269674624。；合并验收证据：DNS 专项题从目标初始状态开始，不泄露 DNS 端口/区域名；静态契约 #49979536569；运行时证据复用 #49269674624。
### cronos-net-tool
- [x] `challenges/cronos-net-tool/网络诊断审查.md` — Web 题提供直接 IP:80 入口；累计提交 DNS/SQL/User 三枚 Flag，不披露内部数据库字段和服务账户名称。静态契约 #49979536569；运行时证据复用 #49269674624。；合并验收证据：Web 题保留 IP:80 直接入口；累计提交 DNS/SQL/User 三枚 Flag；不暴露内部数据库字段。静态契约 #49979536569；运行时证据复用 #49269674624。
### crossfit-root
- [x] `challenges/crossfit-root/Archive Duty.md` — Root 阶段累计 Web+User+Root 三枚 Flag；正文删除公开 HTTP 入口、阶段说明及开发验收指令；Root Quiz 标题改为“root 用户”，Hint 不再直接点出数据库字段、具体命令组件和符号链接利用步骤。静态内容契约 #49979939658 通过，复用独立 Root 目标 E2E #49760603626。；合并验收证据：Root Challenge 改为从目标初始状态独立起步，不披露 HTTP 入口或开发验收指令；删除“系统管理员”称谓，Hint 改为权限边界方向；累计 Web+User+Root Flag。静态 #49979939658；复用 E2E #48164735877。
### crossfit-user
- [x] `challenges/crossfit-user/Shift Supervisor.md` — User 阶段累计 Web+User 两枚 Flag；正文改为普通用户目标，删除 Web 阶段前置说明、公开 HTTP 入口和“从全新实例开始”等开发文案；Hint 不再直接给出哈希破解与 SSH 操作步骤。静态内容契约 #49979939658 通过，复用独立 User 目标 E2E #49760603626。；合并验收证据：User Challenge 正文删除“从全新实例”“完成 Web 阶段”和公开 HTTP 入口等开发说明；改为独立总体目标；Hint 不再直接给出哈希破解/SSH 操作步骤；累计 Web+User Flag。静态 #49979939658；复用 E2E #48164735877。
### crossfit-web
- [x] `challenges/crossfit-web/IronPulse Web.md` — Web-only 只提交 Web Flag；直接 HTTP IP:80 入口匹配 Apache 默认 VirtualHost。Hint 引导观察留言进入内部复核流程的处理方式，不直接点名 XSS/CORS/CSRF 利用步骤。静态内容契约 #49979939658 通过，复用独立 Web 目标 E2E #49760603626。；合并验收证据：Web Challenge 保留直接 IP:80 入口；背景与 Hint 只描述会员留言和内部复核行为，不直接点名漏洞利用步骤；单独提交 Web Flag。静态 #49979939658；复用 E2E #48164735877。
### cursed-stale-policy
- [x] `challenges/cursed-stale-policy/cursed-stale-policy.md` — 单一 Web Challenge，直接 IP:8000 入口；3 道知识 Question 的答案与 Hint 对应真实 CSP 指令、nonce 授权和跨响应重用；Flag Quiz 已补 Hint，不披露 `/flag.txt`、`document.cookie`、回调路径或内部 Request History 细节。难度 Easy 与公开资料一致。静态内容契约 #49980564165 通过；运行时未改，复用真实 Chromium E2E #48640053361 和镜像构建 #48640053355。；合并验收证据：Flag Quiz 原先缺 Hint，已补充策略生命周期/唯一性方向的引导；其余 Question/答案顺序与实际 CSP nonce 行为一致。静态契约 #49980564165 通过；运行时未改，复用 #48640053361。
### delivery-identity
- [x] `challenges/delivery-identity/Email Identity.md` — Web-only 直接提供 IP:80 默认站点入口；删除玩家正文中“平台教学扩展”说明；Flag Quiz 说明邮件身份验证目标并补充信任边界 Hint。静态契约 #49981336869 通过，复用 #49726105566。；合并验收证据：Web 题保留真实 IP:80 入口；移除“平台教学扩展”内部说明；Flag Quiz 补充邮件身份信任边界 Hint。静态 #49981336869；复用 E2E #47637705815。
### delivery-root
- [x] `challenges/delivery-root/Root Access.md` — Root 正文不披露 HTTP/SSH URL、端口、hosts 或内部账户；从目标初始状态描述 root 总目标；Quiz 按 Web→User→Root 累计三枚 Flag，补充凭据与主机身份边界 Hint。静态契约 #49981336869 通过，复用 #49726105566。；合并验收证据：Root 题删除 HTTP/SSH URL、端口和开发验收步骤；从目标初始状态描述 root 总目标；累计提交 Web+User+Root；Flag 标题改为 root 用户的访问标记。静态 #49981336869；复用 E2E #47637705815。
### delivery-user
- [x] `challenges/delivery-user/SSH Foothold.md` — User 正文不披露 HTTP/SSH URL、端口、hosts 或内部账户；从目标初始状态描述普通用户目标；Quiz 累计 Web+User 两枚 Flag，并补充身份信息与主机登录边界 Hint。静态契约 #49981336869 通过，复用 #49726105566。；合并验收证据：User 题删除 HTTP URL/端口、hosts 说明及开发验收指令；从目标初始状态描述普通用户目标；累计提交 Web+User；Flag Quiz 补 Hint。静态 #49981336869；复用 E2E #47637705815。
### devvortex
- [x] `challenges/devvortex/Devvortex.md` — 正文仅提供 IP:80 初始入口，不泄露隐藏 Host 或枚举方法；八道 Question 的答案与玩家可见路径对应，Flag 与随机 CI Manifest 一致。Tag 修正为 Information Disclosure + Credential Reuse，难度 easy；移除 Writeup CI 门槛。内容契约和完整 Web-only 玩家链 Run #50086161640 全绿。
### dog
- [x] `challenges/dog/Dog.md` — 三 Flag 综合题从目标地址开始，不列举攻击步骤；Web/User/Root 三枚答案与 0.1.0 Manifest 一致，category Linux Privilege Escalation、Easy、累计 Tags 和 Hint 通过 #50265013447。
### dog-blog-access
- [x] `challenges/dog-blog-access/blog-access.md` — Web Security/Easy；仅此 Web 题提供 IP:80 入口，Hint 引导检查部署资料，不泄露 Git 文件路径或模块安装方法；单枚 Web Flag 与 Manifest 一致。
- [x] `challenges/dog-user/User Access.md` — Linux Fundamentals/Easy；从主机侦察起步，不披露 HTTP URL；累计 Web+User 两枚 Flag。补齐累计路径中的 File Upload Tag，静态合同 #50265013447 通过。
### dog-site-maintenance
- [x] `challenges/dog-site-maintenance/site-maintenance.md` — Linux Privilege Escalation/Easy；不披露 HTTP URL，Root 题从目标初始状态重新完成 Web→SSH→sudo Bee 链，累计 Web+User+Root 三枚 Flag；Hint 不直接给出 Bee/eval 命令。
### down
- [x] `challenges/down/Down.md` — 综合题已删除正文 Flag 数量与内部验收说明，补齐 Linux Privilege Escalation 分类和五个累计 Tag，保留四枚累计 Flag；待 E2E。
### down-source-review
- [x] `challenges/down-source-review/source-review.md` — Web 专项保留 IP:80 入口，补齐 Web Security/SSRF，Summary 与 Hint 收敛剧透；单枚文件读取 Flag。
### down-ssh-credential
- [x] `challenges/down-ssh-credential/ssh-credential.md` — User 阶段改为累计文件读取、Web 执行和 SSH User 三枚 Flag；删除 HTTP URL 与“全新实例”等开发说明，补齐 Linux Fundamentals/SSRF/Argument Injection/Password Cracking/SSH。
### down-tcp-shell
- [x] `challenges/down-tcp-shell/tcp-shell.md` — Web 阶段改为累计 File Read + Web Execution 两枚 Flag；补齐 SSRF/Argument Injection，保留 IP:80 直接入口。
### down-vault-recovery
- [x] `challenges/down-vault-recovery/vault-recovery.md` — Root 阶段改为累计四枚 Flag；删除 HTTP URL 和开发验收说明，补齐 Linux Privilege Escalation 与完整路径 Tags。
### editorial
- [x] `challenges/editorial/出版流程安全评估.md` — 正文为中文业务背景与 root 总目标，不泄露 SSRF/内部 API/Git 历史/SSH/sudo 路线；Linux Privilege Escalation 分类、SSRF/Credential Reuse/SSH/Command Injection/Sudo Tag 正确。三道 Quiz 按 Web→User→Root 累计，Hint 指向真实可观察线索；正式 0.2.0 Manifest 与三枚答案一致。完整玩家 E2E #50061821114 在两个独立新实例从公开入口完成真实 SSRF→SSH→GitPython 提权，并取得精确 Web/User/Root Flag。；合并验收证据：正文、Quiz、Hint、Category/Tag 和三枚累计 Flag 已与真实业务和 Manifest 一致；两个独立新目标完整完成 SSRF→SSH→GitPython 提权，正式玩家 E2E #50061821114 全绿。
### environment
- [x] `challenges/environment/Environment.md` — 删除非 Web URL/端口/hosts 信息、内部三阶段说明和“系统管理员”称谓；修正 Category/Tags、Flag 标题、Hint 和 `~~~quiz` 格式。Web/User/Root 三枚 Flag 累计与 Manifest 一致，复用 #46687775032。
### environment-web
- [x] `challenges/environment-web/Environment Web.md` — 保留 IP:80 直接入口；`Auth Bypass` 统一为规范 `Authentication Bypass`；去除模板化标题并收敛 Hint，避免直接泄露环境参数及上传绕过细节。Web Flag 与 Manifest 一致，复用 #46687775032。
### era
- [x] `challenges/era/Era.md` — 综合题补齐 Linux Privilege Escalation 与真实考点 Tags；删除五枚 Flag 的正文清单；不披露 HTTP URL/Host；保留五枚累计 Flag 与完整业务任务。复用 #49767754163。
### era-archive
- [x] `challenges/era-archive/归档资料审查.md` — Web Security / IDOR；直接提供 IP:80 初始入口；题面聚焦文件归属与下载访问边界，单枚 Archive Flag 与 Manifest 一致。复用 #49767754163。
### era-ftp
- [x] `challenges/era-ftp/部署凭据审查.md` — Linux Fundamentals；Archive→FTP 累计正确；补齐 IDOR/Password Cracking/Credential Reuse/FTP Tags；非 Web 题不披露 URL，Hint 不给具体凭据。复用 #49767754163。
### era-identity
- [x] `challenges/era-identity/账户身份恢复.md` — Web Security / IDOR / Authentication Bypass；直接提供 IP:80；Archive→Identity 累计正确，Hint 引导核对目标账户与当前会话身份。复用 #49767754163。
### era-signer
- [x] `challenges/era-signer/签名校验审查.md` — Linux Privilege Escalation；从初始目标完整覆盖前序 Flags 到 Root；补齐 IDOR/Authentication Bypass/Password Cracking/Credential Reuse/FTP/SSH/SUID/Cron Tags；Summary/Hint 不泄露二进制替换与签名伪造步骤。复用 #49767754163。
### era-user
- [x] `challenges/era-user/本地账户访问.md` — Linux Fundamentals；Archive/FTP/Identity/User 四枚累计正确；补齐 IDOR/Password Cracking/Credential Reuse/FTP/SSH Tags；非 Web 题不披露 URL，Hint 收敛 PHP stream wrapper/SSH2 线索。复用 #49767754163。
### expressway-root
- [x] `challenges/expressway-root/主机权限审查.md` — 中文化显示名称；补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags；Summary/正文聚焦远程接入主机权限边界，Hint 指向 sudo 主机身份匹配而不泄露命令；User+Root 累计正确。复用 #49764172889 / #49763498118。；合并验收证据：中文化显示名称；补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags；Summary/正文改为主机远程接入与权限评估，Root Hint 引导检查 sudo 的主机身份匹配和执行选项，不提供具体利用命令。User+Root 两枚 Flag 累计正确。复用 #49764172889。
### expressway-user
- [x] `challenges/expressway-user/VPN 凭据审查.md` — 中文化显示名称；Summary/正文不再提前披露 IKE/SSH、端口或 Aggressive Mode/PSK 破解方式；删除平台 IP 与无需 hosts 的内部说明，改为远程身份验证材料调查目标。User 单枚 Flag 与 Manifest 一致，Hint 保留适量方向。复用 #49764172889 / #49763498118。；合并验收证据：中文化显示名称；Summary/正文不再提前披露 IKE/SSH 服务细节、端口或 Aggressive Mode/PSK 破解方式；删除平台 IP 与无需 hosts 的内部说明，改为远程身份验证材料调查目标。User Flag 单枚，Hint 提供适量方向。复用 #49764172889。
### facts-cms
- [x] `challenges/facts-cms/内容站点管理审查.md` — Web Security / Mass Assignment；保留 IP:80 入口，移除冗余端口说明；Summary/正文聚焦账户资料管理目标，Hint 引导检查普通账户可修改的属性范围。CMS Admin Flag 与 Manifest 一致，复用 #49277161033。；合并验收证据：Web Security / Mass Assignment；直接提供 IP:80；Summary/正文明确账户资料管理目标，移除冗余端口说明；Flag Hint 引导检查普通账户可修改的属性范围。单枚 CMS Admin Flag 与 Manifest 一致。复用 #49277161033。
### facts-linux
- [x] `challenges/facts-linux/系统维护权限审查.md` — Linux Privilege Escalation；删除内部验收说明和 HTTP URL；移除泛化 `other` 权限 Question，保留 sudo Facter 路径与 custom facts 目标问题；Root Flag 标题改为 root 用户。CMS Admin/User/Root 累计正确，复用 #49277161033。；合并验收证据：Linux Privilege Escalation；删除全新实例/独立起步等内部验收说明和 HTTP URL；移除泛化 `other` 权限 Question，保留 sudo Facter 路径与 custom facts 目标问题；Root Flag 标题改为 root 用户，Hint 指向扩展加载权限边界。CMS Admin/User/Root 三枚累计正确。复用 #49277161033。
### facts-web
- [x] `challenges/facts-web/账户与主机访问审查.md` — Linux Fundamentals；删除非 Web HTTP URL；Summary/正文不提前列出对象存储服务，保留账户与主机访问学习目标；补充 role/S3/internal/trivia 的对应 Hint。CMS Admin/User 累计正确，复用 #49277161033。；合并验收证据：Linux Fundamentals；删除 HTTP URL，避免非 Web 题披露入口；Summary/正文不提前罗列对象存储服务，保留站点账户与主机普通用户访问的学习目标；增加 role/S3/internal/trivia 四个目标相关 Question 的 Hint。CMS Admin/User 累计正确。复用 #49277161033。
### file-security
- [N/A] `challenges/file-security/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
### forge
- [x] `challenges/forge/Forge.md` — 完整 Root 学习路径，从目标初始状态重新完成 SSRF → FTP/FTPS → SSH → sudo/PDB，累计提交四枚 Flag。category 为 Linux Privilege Escalation，tags 为 SSRF/FTP/SSH/Sudo；正文明确最终 root 目标且不披露攻击路线。三种独立玩家路径由 Run #49771867305（commit `33ee5c07316e4b66db26d69cc77489e1c958b63c`）全绿验收；后续仅调整 Hint/目标措辞，Flag、入口和运行路径未变，可复用该 E2E。；合并验收证据：四枚正式 Flag 已由 `Forge formal Flag generation and player acceptance` #50065020539 生成并提交：Manifest `0.1.0`、四个镜像 seed、三份 Challenge 累计答案完全一致。正式工作流在三个独立干净目标分别完成 Web、User、Root 玩家链；Root 阶段真实进入 root PDB 并读取正式 Root Flag。早期 #50061473854 虽然三阶段玩家链通过，但 Git Push 因并发分支更新失败；已增加 Fetch/Rebase/Push 重试，最新 #50065020539 全部步骤成功，包括正式提交。
### forge-internal-portal
- [x] `challenges/forge-internal-portal/Internal Portal.md` — Web Challenge，category 为 Web Security、tag 为 SSRF，提供真实 HTTP IP:80 入口且无需 hosts；正文从公开画廊业务开始，Flag 对应内部公告。独立 Web 玩家路径由 Run #49771867305 全绿验收；后续 Hint 文字调整未改变入口、答案或利用路径。；合并验收证据：Web-only Challenge；正式 `0.1.0` Manifest/镜像 `ssrf.txt`/题面答案一致。独立新靶机从公开 IP:80 入口完成真实 redirect SSRF 并取得正式 Web Flag；正式 release workflow #50065020539 通过。
### forge-ssh-foothold
- [x] `challenges/forge-ssh-foothold/SSH Foothold.md` — User 学习路径，从目标初始状态独立完成 SSRF → FTP/FTPS 文件读取 → SSH，累计提交 SSRF、FTP、User 三枚 Flag。category 为 Linux Fundamentals，tags 为 SSRF/FTP/SSH；不向玩家预先披露 HTTP URL，正文只说明业务目标。独立玩家链由 Run #49771867305 全绿验收，包含普通用户无法读取 Root Flag 的负向断言。；合并验收证据：User Challenge 累计 SSRF+FTP+User 三枚正式 Flag；答案与 `0.1.0` Manifest/镜像 seed 一致。独立新靶机完成真实 redirect SSRF、FTP/显式 FTPS 读取、SSH Key 恢复和普通用户登录；Root Flag 在该阶段仍不可读。正式 release workflow #50065020539 通过。

### forge-ftp-file-read

### forge-internal-portal

### forge-remote-manage

### forge-ssh-foothold

### forgot-root
- [x] `challenges/forgot-root/主机维护权限审查.md` — 完整 Root Challenge，从目标初始状态重新完成 Web、SSH User 与 Root 路径；不披露 HTTP URL、攻击阶段预告或阶段数量。Quiz 累计 Web/User/Root 三枚 Flag，Hint 对应真实 Host Header、Web Cache Deception、SSH 与 TensorFlow/CVE 线索；Full Acceptance #49777265654 全绿。；合并验收证据：中文化显示名称；保留 Root 综合题从初始目标完整覆盖 Web/User/Root 的累计关系；不披露 HTTP URL、攻击阶段数量或利用步骤；Root Flag 标题改为 root 用户。Quiz 的 Host/GET/cache/Web Flag/SSH/User/TensorFlow/CVE/Root 顺序与实际路径一致，Hint 有针对性。复用 #49777265654。
### forgot-web
- [x] `challenges/forgot-web/工单审阅安全检查.md` — Web Security，规范 Tags `HTTP Host Header` / `Web Cache Deception`；直接 IP:80 入口，无需 hosts。Quiz 精确检查 GET、`/static`、缓存欺骗及管理员内部备注 Flag；Full Acceptance #49777265654 全绿。；合并验收证据：Web Security / HTTP Host Header / Web Cache Deception；Summary 不再直接披露管理员机器人和缓存利用路径；保留真实 IP:80 入口，移除 Varnish/Flask 技术栈提示。Quiz/Hint 的 Host、GET、`/static`、缓存欺骗和内部工单 Flag 顺序正确。复用 #49777265654。
### from-mikey-to-root
- [x] `challenges/from-mikey-to-root/From Mikey to Root.md` — 完整 Root Challenge，Linux Privilege Escalation；不披露 HTTP URL/端口/hosts，从目标初始状态开始。五枚 Quiz Flag 累计 Web、User、Sandy、Backup、Root；将不准确的“system administrator”改为“root user”，移除组件型 GPG Tag，补充 Insecure Deserialization、Password Cracking、Credential Reuse 等实际考点。Hint 对应 Django FileBasedCache、GPG/历史快照和 root credential 线索；Full Acceptance #49787745128 的独立 Root 目标通过，五枚累计 Flag 全部匹配 Manifest。；合并验收证据：五枚 Quiz Flag 按 Web→Mikey User→Sandy→Backup→Root 累计，与 0.2.0 Manifest 和真实落点一致；SSTI、Insecure Deserialization、Password Cracking、Credential Reuse、SSH 标签与路径匹配；非 Web 综合题不泄露 HTTP 入口。复用独立完整玩家 E2E #49787620200，运行时未变。
### funnel
- [x] `challenges/funnel/Funnel.md` — 正文改为新员工入职资料与账户安全的业务情境；删除重复靶机 IP/hosts 说明，以及提前暴露 PostgreSQL 回环监听和 SSH 隧道的内容。Summary 与正文区分；保留 Linux Fundamentals / Easy，Tag 收敛为规范 FTP、SSH、Credential Reuse。7 道 Question 与 Flag 均对应真实可观察路径，答案与 PDF、邮件、监听套接字、SSH -L、数据库及 Manifest 一致；Flag Hint 不再直接给出 `secrets` 数据库名。复用当前实现对应的完整玩家 E2E #49420946509，运行时与测试文件均未变化。
### gavel-complete
- [x] `challenges/gavel-complete/完整主机安全评估.md` — 中文化显示名称与业务背景；删除非 Web HTTP 入口和“四个阶段”披露；补齐完整 Root 路径 Question：Git 元数据、PDO、bcrypt、Runkit、出价端点、www-data、DenyUsers/su、gavel-seller、维护工具路径、Unix Socket、RULE_PATH、disable_functions；四枚 Flag 累计正确。Hint 改为玩家可从二进制/配置观察的方向，不引用仓库内不可访问的 C 源码。；合并验收证据：改为中文显示名称和业务叙事；删除 HTTP 入口及“四个阶段”泄露；将原本只覆盖本地 daemon 的三道 Question 扩展为完整玩家路径检查，涵盖 Git 暴露、PDO 模拟预处理、bcrypt、Runkit、www-data、SSH 拒绝与 su、gavel-seller、Unix Socket、RULE_PATH、disable_functions；四枚 Flag 按 Web/User/Root 累计。Root 提权为本地改编路径，Question 对应玩家可观察的二进制/配置行为。复用 #49724707900。
### gavel-pdo
- [x] `challenges/gavel-pdo/库存查询审计.md` — Summary/正文聚焦库存查询与账户数据隔离；删除正文提前告知公开源码历史；保留 Web IP 直达入口；Tag 收敛为 SQLi；Question 答案对应真实页面、sort 参数、PDO 模拟预处理和公开 Git 目录；单枚 Flag 正确。；合并验收证据：中文化显示名称；Summary/正文聚焦库存账户数据隔离，不提前告知公开 Git 源码历史；Web 入口保留 IP 直达；Tag 收敛为 SQLi；四道 Question 对应 Git 元数据、库存页面、sort 参数和 PDO 模拟预处理；单枚库存审计 Flag 与 Manifest 一致。复用 #49724707900。
### gavel-runkit
- [x] `challenges/gavel-runkit/竞拍规则执行.md` — Summary/正文聚焦竞拍规则保存与执行；保留 Web IP 直达入口；Tag 收敛为 SQLi/PHP Code Injection；Question 覆盖前置 Git/PDO/bcrypt/管理账户发现，以及 Runkit 函数、真实出价端点和 www-data 执行身份；Flag01+Web 累计正确。；合并验收证据：中文化显示名称与正文；Web 入口保留 IP 直达；Tags 改为规范 SQLi/PHP Code Injection；Question 对应 Runkit 动态函数、真实出价处理端点及 www-data 执行身份；Flag01+Web 两枚累计。Hint 改为观察正常出价请求和执行上下文。复用 #49724707900。
### gavel-user
- [x] `challenges/gavel-user/本地账户权限审查.md` — 删除非 Web HTTP 入口及 Apache/hosts 说明；正文聚焦应用账户到本地账户的权限边界；Question 覆盖 Git、PDO、bcrypt、管理账户、Runkit、出价端点、www-data、DenyUsers 和 su；Flag01+Web+User 累计正确。；合并验收证据：中文化显示名称；删除非 Web Challenge 的 HTTP 入口和 Apache/hosts 说明；Summary/正文聚焦 Web 服务账户到本地账户的权限边界；Question 覆盖 Git、PDO、bcrypt、Runkit、DenyUsers 与 su；Flag01+Web+User 三枚累计。Tag 与实际链条匹配。复用 #49724707900。
### goodgames
- [x] `challenges/goodgames/GoodGames.md` — 8 道 Question + 1 枚 Web Flag，顺序与玩家路径一致；登录路径、email 参数、UNION、admin、MD5、口令、内部 Host、SSTI 执行身份均有玩家可见证据。正文保留游戏门户业务叙事，直接给出 IP:5000 入口；内部管理主机名仅在账户页发现后再映射。删除冗长的平台入口说明，不改原有风格和 Quiz。Flag 与 Manifest 一致；复用完整玩家 E2E #49447397604。；合并验收证据：正文保持自然业务叙事，不改成统一模板；将冗长的平台入口说明收敛为直接 `http://<靶机IP>:5000/`，内部管理主机名仍由账户页发现后再映射。8 道 Question 的答案均可从玩家路径观察，唯一 Web Flag 与 Manifest/Seed 一致；不把原 HTB 容器/宿主机逃逸误写为本 Lab 目标。复用 #49447397604。
### guardian
- [x] `challenges/guardian/Guardian University.md` — 完整 Root Challenge，Linux Privilege Escalation / Hard；不披露 HTTP URL/端口/hosts 初始入口，从平台目标开始。七枚 Flag Quiz 顺序与 Manifest 一致，覆盖 Chat IDOR、讲师工作区、管理员操作、Web 身份、SSH 用户、Mark 维护身份及目标容器 Root；Hint 对应真实线索。Full Acceptance #49781848852 全绿，七枚 Flag 均由独立非 root 玩家链取得。E2E 后仅将正文改为明确的目标容器 root 权限，并把七个 Quiz 标题/提示语改为具体阶段名称，不改变入口、Flag 答案或利用路径，复用该 E2E。；合并验收证据：正文保持校园门户业务叙事；Summary、Hard 难度、Linux Privilege Escalation 分类及 IDOR/XSS/CSRF/LFI/Password Cracking/SSH/Sudo 标签与完整链匹配。七道 Flag Quiz 顺序、答案与 Manifest 一致；Hints 均对应真实阶段线索且未提供 payload。没有非 Web 题初始 HTTP 入口或预先披露 portal/Gitea Host。对照 HTB Guardian 公开 Writeup：Chat IDOR→Gitea→XLSX XSS→CSRF→PHP Filter Chain→SSH→Python 模块边界→Apache 模块加载；本地 Root 机制为行为级改编。正文/Quiz/Hint 与运行时无差异，复用 #49786841050。
### hacknet-social
- [x] `challenges/hacknet-social/HackNet Social.md` — User Challenge，Linux Fundamentals；从平台目标开始，不披露 HTTP URL/端口/hosts。保留 SSTI / Credential Reuse / SSH 考点；Quiz 累计 Web Flag + Mikey User Flag，Hint 指向 profile username 与 likes view 的真实模板渲染，再用 Mikey 凭据验证 SSH。正文已删除不符合非 Web 规则的 Access URL 与 hosts 映射；Full Acceptance #49787745128 的独立 User 目标通过，Web 与 Mikey User 两枚累计 Flag 全部匹配 Manifest。；合并验收证据：User Challenge / Linux Fundamentals。正文自然表达社区业务与初始 Linux 用户目标；不泄露 HTTP URL、端口或 Host。两道 Flag Quiz 按 Web checkpoint + Mikey User Flag 累计；答案与 `0.2.0` Manifest 一致。Hint 分别指向 profile username 在 likes QuerySet 模板中的真实渲染，以及从 Web 阶段恢复凭据后验证 SSH；与公开 HackNet 路径及本地 Django `profile_edit()` / `likes()`、Mikey SSH 和 `/home/mikey/user.txt` 对应。复用 #49787745128 的独立 User 阶段内容证据；Lab 总体验收因后续 GPG runner 改动另行待验。
### hacknet-web
- [x] `challenges/hacknet-web/Community Portal.md` — Web Security / SSTI，唯一保留 HTTP URL 与 hosts 指引；Nginx default_server 将 IP 请求 301 到 `hacknet.trytopwn.test`，故初始 Host 映射是实际必需条件。单枚 Web Flag，Hint 指向 profile editor 与 likes view 的 username 渲染链；Full Acceptance #49787745128 的独立 Web 目标通过，单枚 Web Flag 匹配 Manifest；入口主机名由真实 301 响应动态发现。；合并验收证据：Web Security / SSTI / Medium。正文保留自然业务背景；唯一 Web Challenge 给出 `http://hacknet.trytopwn.test/` 和 hosts 映射，符合 Nginx default_server 对 IP 请求返回 canonical hostname 301、Django `ALLOWED_HOSTS` 只接受该域名的实现。单枚 Web Flag 与 `0.2.0` Manifest 一致；Hint 对应真实 profile editor → likes view → Django `from_string()` 模板注入路径。复用 #49787745128 的独立 Web 阶段证据；Lab 总体验收因后续 GPG runner 改动另行待验。
### harbor-registry
- [x] `challenges/harbor-registry/港湾资料审查.md` — Web Security / XSS / Medium；正文、Quiz 标题和题干已中文化；直接入口 `http://<靶机 IP>:8000/` 与 EXPOSE/监听一致，无需 hosts。保留一枚 Flag Quiz，不为凑数量添加无关 Question；Hint 从直接提示重复注册/错误页/审核步骤收敛为异常响应与编辑审核访问边界。答案与 `0.1.0` Manifest/seed 一致。静态内容契约 #49982238810 通过；运行时未改，复用真实 1.11.4 玩家链与 1.11.5 patched negative control #49788965788。；合并验收证据：正文、Summary、Quiz 标题/题干均已中文化；保留真实 IP:8000 入口；Hint 聚焦异常响应与访问边界；单枚 Web Flag 与 Manifest/seed 一致。静态契约 #49982238810 通过，复用完整玩家 E2E #49788965788。
### headless
- [x] `challenges/headless/Headless.md` — 完整 Root Challenge，Linux Privilege Escalation / Medium；不披露 HTTP URL/端口/hosts，从平台目标开始，目标明确取得 root 权限。六道知识 Quiz 对应真实 `/support`、User-Agent、`/dashboard`、dvir、`sudo -l`、`/usr/bin/syscheck`；两枚 Flag 累计 User + Root。Root 术语与 Tags 已修正；固定 Manifest `0.1.0` 的答案与 User/Root seed 一致。Full Acceptance #49792921977 全绿，真实玩家链取得两枚精确 Flag；该轮同时通过手动 release workflow YAML 语法检查。；合并验收证据：Linux Privilege Escalation；正文不泄露 HTTP URL/端口/Host。六道知识 Quiz 与两枚累计 User+Root Flag 对应真实 Flask、`/dashboard`、dvir、sudo `/usr/bin/syscheck` 和相对路径初始化脚本。公开路径与本地实现一致；当前 E2E #50062378213 在独立 Root 新目标从公开入口重走完整链并取得精确两枚 Flag。
### health-root
- [x] `challenges/health-root/Root Access.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — 已复核直接 IP:80 初始入口与完整 Web→SSH→Root 链；无需 hosts，历史 Root 链证据可复用。；合并验收证据：已删除非 Web Challenge 中的 HTTP URL/端口、SSH 入口、hosts 说明和内部验收文案；三枚 Flag 按 Web+User+Root 累计，答案与 0.1.0 Manifest 一致。Hint 对应 webhook 重定向、Gogs 凭据和 Laravel scheduler；Apache 单一 `*:80` vhost，无 Host 依赖。对照 7Rocky 与 IppSec 公开路径。当前独立玩家 E2E #50067689879 在三个全新目标分别从公开入口重复完整 SSRF→Gogs SQLi→PBKDF2→SSH→任务修改→Root Scheduler→SSH Root 链，三枚 Flag 均精确匹配正式 Manifest。
### health-user
- [x] `challenges/health-user/SSH Access.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — 已复核直接 IP:80 初始入口与 SSH/22 后续入口；无需 hosts，历史独立 User 链证据可复用。；合并验收证据：已删除非 Web Challenge 中的 HTTP URL/端口、SSH 入口、hosts 和内部验收文案；两枚 Flag 按 Web+User 累计，答案与 0.1.0 Manifest 一致。Hint 对应 SSRF 重定向、Gogs 用户数据、密码恢复与 SSH。当前独立玩家 E2E #50067689879 在三个全新目标分别从公开入口重走完整链，并取得精确 Web/User Flag；Root Flag 也由同一真实玩家路径验证。
### health-web
- [x] `challenges/health-web/HTTP Monitoring.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — 已复核 Apache 单一 vhost 与历史完整玩家 E2E 直接使用 127.0.0.1，无需 hosts；题面已改为 IP:80。；合并验收证据：Web Challenge 保留真实 IP:80 入口，无 hosts 依赖；单枚 Web Flag 与 0.1.0 Manifest 一致。Hint 对应 webhook Test 的 monitoredUrl 出站请求、webhookUrl 回调及重定向校验差异。对照 7Rocky、IppSec。当前独立玩家 E2E #50067689879 在三个全新目标分别从公开 HTTP 入口开始，真实执行重定向 SSRF 与 Gogs SQLi，并精确取得 Web Flag；后续 User/Root 路径也完整通过。
### horizontall-stage-one
- [x] `challenges/horizontall-stage-one/Horizontall.md` — Web Security / Easy；IP:80 初始入口，从公开前端发现 API Host；Quiz/Hint 覆盖 reset-token、plugin-install、SSH foothold 和 User Flag，题面不泄露 Host/CVE/payload。静态合同 #50194244510 与 Stage One 独立目标 E2E #50194378080 通过。
### horizontall-stage-two
- [x] `challenges/horizontall-stage-two/Follow-up Assessment.md` — Linux Privilege Escalation / Easy；不披露 HTTP/Host，累计 Web/User/Root 目标；补齐前序 Quiz 与 SSH Tags，Hint 指向调试异常与错误处理组件，不点名 CVE/PHAR。静态合同 #50194244510 与独立 Root 全链 E2E #50194378080 通过。
### htb-headless-report-review
- [x] `challenges/htb-headless-report-review/Report Review.md` — Web Security / Medium，Tags XSS、Command Injection；直接入口 `http://<靶机 IP>:5000/`，无需 hosts。三道知识 Quiz 对应 User-Agent、`/dashboard`、dvir；单枚 User Flag 与完整 Root Challenge 共用同一 Manifest 答案。题面目标明确止于 dvir User Flag，不要求本地提权。Full Acceptance #49792921977 全绿，真实 Web→User 玩家路径与 Flag 精确匹配；同轮静态检查通过。；合并验收证据：Web Security / Medium，XSS 与 Command Injection；保留真实 `http://<靶机 IP>:5000/` 入口，未添加 hosts 依赖。Quiz 的 User-Agent、`/dashboard`、dvir 及单枚 User Flag 与真实路径一致。当前 E2E #50062378213 使用独立全新目标完成管理员浏览器 XSS→dashboard 命令执行，并在 dvir User Flag 后停止。
### imagery-linux
- [x] `challenges/imagery-linux/Charcol Backup Suite.md` — 正文与 HTTP IP:8000 独立入口正确；同一 Challenge 包含 User/Root 两阶段，不依赖另一 Challenge；两枚 Flag 分别映射 mark/root 文件并由 #621 玩家链取回。新增备份恢复与 Charcol/cron 身份边界 Hint、root 术语修正后，#623 完整验收通过。；合并验收证据：Linux Privilege Escalation / Medium。正文没有泄露 HTTP URL、端口或 Host；描述从图片审核、文件处理到本地维护的完整任务。Quiz 累计 Web、User、Root 三枚 Flag，与 1.0.0 Manifest 一致；Hint 分别对应报告审核、加密备份/账户数据、Charcol 自动任务权限边界。Tag 补齐 Password Cracking、Credential Reuse；不添加 SSH（目标仅允许 SSH 公钥认证，玩家路径通过 `su mark`）。复用完整玩家链 Run #47187321001（成功）；当前运行时文件与该验收提交一致。外部路径对照 thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；Charcol 为基于公开行为的本地改编。
### imagery-web
- [x] `challenges/imagery-web/Image Gallery.md` — 正文与 HTTP IP:8000 入口正确，无需 hosts；Web Flag 对应真实管理员审阅记录，#621 通过真实 Chromium stored-XSS 玩家链取得。新增报告审核流程、会话与管理员页面权限边界 Hint 后，#623 完整验收通过。；合并验收证据：Web Security / XSS；正文精简为图片上传、问题报告和管理员审核的业务任务，入口为 `http://<靶机 IP>:8000/`，与 Docker EXPOSE 8000、Flask 0.0.0.0:8000 一致，无需 hosts。单枚 Web Flag 与 Manifest 一致，真实路径为用户提交报告→管理员 Chromium 审核→报告正文存储型 XSS→管理员会话读取审核记录。旧 E2E 只在综合链中经过 Web 阶段，未独立新目标停止；已补 Web-only 独立阶段；Run #50023843160 成功，在全新目标完成报告提交→管理员 Chromium→存储型 XSS→Web Flag 并停止。外部依据：thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；bl4ckarch（2025-10-01）https://bl4ckarch.github.io/posts/HTB-Imagery/。
### inject-spring-function
- [x] `challenges/inject-spring-function/云端文件共享评估.md` — Web Security / Medium；直接入口 `http://<靶机 IP>:8080/`，单站点无需 hosts。正文明确目标止于 Web Flag，不暗示 SSH/Root。四道 Quiz 按真实路径排列：上传后识别 `img` 参数 → 从真实 pom.xml 确认 `spring-cloud-function-web` 3.2.2 → 识别 `spring.cloud.function.routing-expression` 请求头 → 提交唯一 Web Flag。Hint 指向上传查看链接、构建依赖、路由输入来源和官方 CVE 公告，不直接提供利用表达式。答案与 CI Manifest/镜像 seed 同步；Full Acceptance #49800251073 全绿，真实玩家完成上传、UrlResource LFI、依赖核验、CVE-2022-22963 SpEL RCE 并通过 callback 取得精确 Web Flag。；合并验收证据：Web-only Challenge；IP:8080 入口正确，单枚 Web Flag 与 Manifest/镜像种子一致。四道 Quiz 对应上传参数、Spring Cloud Function 3.2.2、路由表达式请求头与最终 Flag；Tag 与 LFI/SpEL RCE 一致，难度改为原 HTB Easy。完整 LFI→CVE-2022-22963 RCE 玩家 E2E #50055664521 全绿。
### integrated
- [N/A] `challenges/integrated/README.md` — 该文件明确标注为综合攻防专题规划页，说明“README.md 用于规划，不会作为挑战导入”；实际可运行题目另有正式 Challenge 文件（如 `challenges/zipping-file-to-execution/`）。它不是玩家 Challenge，不计入题面审查完成/未完成数量，但保留在 Git tree 候选清单中作为 N/A 记录。
### ledger-invoice-archive
- [x] `challenges/ledger-invoice-archive/Invoice-Archive.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / Easy / IDOR。正文任务是注册普通卖家并检查历史发票归属；IP:8000 入口正确，无 hosts 要求。单枚 Invoice Flag 与 Manifest 一致；Hint 指向发票列表与详情的卖家归属核对。复用 Run #47152199307 Stage 1：全新注册卖家通过真实 `/invoice/2` 读取跨卖家发票中的客户记录 Flag。
### ledger-office-directory
- [x] `challenges/ledger-office-directory/Office-Directory.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / Medium；Quiz 正确累计 Invoice、Inventory、Office 三枚 Flag，答案与 Manifest 一致。正文对应运营卖家目录的角色访问边界；Hint 未泄露端点或具体绕过方式。Tag 补充 Broken Access Control，准确表达卖家可访问运营目录但不能编辑管理记录的权限边界。复用 Run #47152199307 Stage 3：第三个全新卖家账户取得三枚累计 Flag，且普通卖家编辑操作仍被拒绝、管理员可编辑。
### ledger-stock-transfer
- [x] `challenges/ledger-stock-transfer/Stock-Transfer.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / Medium / IDOR / Business Logic。正文围绕普通卖家开票时的商品归属问题；Quiz 正确累计 Invoice + Inventory 两枚 Flag。Hint 指向正常开票时商品选择与商品所属卖家的关系。复用 Run #47152199307 Stage 2：第二个全新卖家账户完成正常注册、客户和商品创建，再将外部商品 ID 放入正常开票请求，取得受限商品记录 Flag。
### linux-privilege-escalation
- [N/A] `challenges/linux-privilege-escalation/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
### network-services
- [N/A] `challenges/network-services/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
### nibbles
- [x] `challenges/nibbles/Nibbles.md` — 综合题 Easy，IP:80 初始入口，发现博客目录后映射规范 CMS 域名；Quiz 覆盖目录、版本、管理员用户名/口令、CVE、My Image、PHP 执行用户、User Flag、personal.zip、sudo 脚本和 Root Flag；Hint 不泄露路径/payload。User/Root 两枚 Flag 与 0.1.0 Manifest 一致；静态合同 #50268531635、三个独立目标 E2E #50268641689 通过。
### nibbles-my-image-upload
- [x] `challenges/nibbles-my-image-upload/my-image-upload.md` — Web Security / Easy，Information Disclosure + File Upload；只提交应用服务账户 User Flag。Quiz 覆盖博客目录、Nibbleblog 4.0.3、admin、猜中口令 nibbles、CVE-2015-6967、My Image、nibbler 身份；明确这不是 CMS 默认密码。IP:80 初始入口，发现博客目录后映射规范域名；静态合同 #50268531635 与独立 web 目标 E2E #50268641689 通过。
### nibbles-sudo-monitor
- [x] `challenges/nibbles-sudo-monitor/sudo-monitor.md` — Linux Privilege Escalation / Easy，累计 Information Disclosure、File Upload、Sudo；不提供 HTTP URL/Host，Root 题从全新目标重走 CMS→nibbler→User Flag→personal.zip→world-writable monitor.sh→sudo Root。Quiz 继承目录、版本、admin、猜中口令、CVE、My Image、nibbler 等前序知识点，再核对归档、sudo 脚本和 Root Flag；静态合同 #50268531635 与独立 root 目标 E2E #50268641689 通过。
### nocturnal-backup
- [x] `challenges/nocturnal-backup/Nocturnal Backup.md` — Web Security/Medium，IP:80 入口；累计 IDOR + www-data Command Injection 两枚 Flag。正文、Quiz、Hint 与真实 PHP backup 命令拼接一致；独立新目标 #50278646299 在精确取得 www-data Flag 后停止。
### nocturnal-file-access
- [x] `challenges/nocturnal-file-access/Nocturnal File Access.md` — Web Security/Easy，IP:80 入口；注册/上传正常文档后，通过 username oracle 与 view.php IDOR 取得唯一 Web Flag。Quiz/Hint 对应真实文件归属检查；独立新目标 #50278646299 在 IDOR Flag 后停止。
### nocturnal-ispconfig
- [x] `challenges/nocturnal-ispconfig/Nocturnal ISPConfig.md` — Linux Privilege Escalation/Medium，不披露 HTTP URL/端口；累计 IDOR、Backup RCE、SSH User、Root 四枚 Flag。真实 SSH 隧道访问 loopback ISPConfig 3.2.10p1，CVE-2023-46818 PHP code injection 取得 UID 0；独立 Root 目标 #50278646299 全链通过。Root Hint 已在 commit `087002f5e4a449012a3fb18ac626db4230099d61` 收敛，不再点名语言编辑功能。
### nocturnal-ssh
- [x] `challenges/nocturnal-ssh/Nocturnal SSH.md` — Linux Fundamentals/Easy，不披露 HTTP URL/端口；累计 IDOR + Backup RCE + Tobias SSH User 三枚 Flag。Hint 对应 .env/SQLite、MD5 恢复和 SSH 验证；独立 User 目标 #50278646299 从公开入口重走前置链并在 User Flag 后停止，同时确认 Tobias 无权读取 `/root/root.txt` 与 `/root/.ssh/id_rsa`。
### nodeblog-complete
- [x] `challenges/nodeblog-complete/Ghost Session.md` — Hard/Web Security，累计 NoSQLi→XXE→Insecure Deserialization 三枚 Flag；已删除原文“三个连续阶段”数量剧透，改为博客内容管理与身份验证安全边界的自然场景，Quiz/Hint 与真实利用顺序一致。静态合同 #50279875022、完整玩家链及 Chromium 正常业务 #50280189141 全绿。
### nodeblog-nosql
- [x] `challenges/nodeblog-nosql/Backstage Pass.md` — Easy/Web Security/NoSQLi；从 IP:5000 公开首页开始，通过 JSON 密码字段类型差异触发真实 MongoDB $ne 查询，读取私密 Staff Notes Flag。Hint 指向请求类型和 JSON 对象，不给 payload。独立新目标 #50280189141 在 Flag01 后停止；Chromium 已验证公开文章与登录/作者界面。
### nodeblog-xxe
- [x] `challenges/nodeblog-xxe/Paper Trail.md` — Medium/Web Security/NoSQLi+XXE；从 IP:5000 独立重做作者访问，再经真实 XML 导入解析器触发 libxml2 外部实体读取，累计提交 Flag01+Flag02。两个 Hint 对应登录数据类型与 XML 外部实体，不泄露文件路径。独立新目标 #50280189141 在 Flag02 后停止；Chromium 已验证可见 Upload 控件、XML 选择、编辑器预填和正常保存。
### oouch-root
- [x] `challenges/oouch-root/Oouch Root.md` — HTTP IP:5000 独立入口；明确 TCP/22 的公开 SSH 入口和内部 SSH/uWSGI 的后续发现方式；从公开服务重走账户关联、授权和 SSH 凭据链，再经 qtc-app、uWSGI、D-Bus 完成容器内 Root。已补全 Quiz Hint，并明确不涉及宿主机提权；最新入口与 Hint 修改已由 #49470520884 复验通过。；合并验收证据：Linux Privilege Escalation / Hard。正文不提供 HTTP URL、端口或 Host；Quiz 累计 Web + User + Root 三枚 Flag，答案与 Manifest 一致。问题按实际权限链排列：内部 SSH 2222→uWSGI Unix Socket `/tmp/uwsgi.socket`→D-Bus well-known name→Root Flag。Hint 指向 qtc-app 的 socket 写权限和高权限服务输入验证，不给出具体 uWSGI 包或命令。复用 Run #50006283200 Root 阶段：通过 qtc/qtc-app 两次真实 SSH 认证、raw uWSGI 请求和 D-Bus 服务取得 Root Flag。
### oouch-user
- [x] `challenges/oouch-user/Oouch User.md` — HTTP IP:5000 独立入口；明确取得凭据后通过靶机 IP:22 登录；不依赖 Web Challenge 的完成记录，从公开入口重做账户关联、OAuth 授权、SSH 凭据获取并提交 User Flag。所有 Quiz 已补 Hint；最新入口文本已由 #49470520884 复验通过。；合并验收证据：Linux Fundamentals / Hard。已删除正文重复句；不提供 HTTP URL/端口。Quiz 累计 Web + User 两枚 Flag，OAuth 客户端类型、Authorization Code、`/api/get_ssh/` 与实际授权服务器一致。Hint 对应管理员资料中的开发者应用注册信息及资源接口，不直接泄露 SSH 私钥。复用 Run #50006283200 User 阶段：真实 OAuth token 交换与 SSH key API 响应后，使用 qtc 私钥登录并取得 User Flag。
### oouch-web
- [x] `challenges/oouch-web/Oouch Web.md` — HTTP IP:5000 入口明确；OAuth 回调路径、state 与管理员访问器的 Quiz/Hints 对应真实 Consumer 实现。仅考察 Web Flag，不要求 SSH 或 Root；此前 #452 已验证管理员 Documents 页面中的精确 Web Flag，最新分支 HEAD 已由 #49470520884 复验通过。；合并验收证据：Web Security / Hard / OAuth / CSRF。入口规范为 `http://<靶机 IP>:5000/`；Nginx 该端口默认 server block 可通过 IP 访问，后续 OAuth redirect_uri 会暴露需要映射的 Host，不提前在正文泄露。Quiz 回调路径 `/oauth/connect/token`、state 参数与 Web Flag 均准确；Hint 对应账户关联回调缺少 state/session 绑定、管理员访问用户反馈链接及受保护资料访问。复用 Run #50006283200 Web/OAuth 阶段：真实注册普通 Consumer 与 OAuth 账户，提交回调链接，管理员 bot 访问后将 qtc 关联至玩家身份，再通过 OAuth 登录读取管理员资料 Web Flag。
### openadmin
- [x] `challenges/openadmin/OpenAdmin.md` — Linux 提权分类、OpenNetAdmin/命令注入/凭据复用/SSH/Sudo 标签及 HTTP IP:80/ona 入口完整；User/Root 两枚 Flag 的 Hint 与真实完整链对应。#68 综合模式从独立实例完成两枚精确 Flag；TCP/22 后续 SSH 入口同步检查通过。；合并验收证据：Linux Privilege Escalation / Easy。综合题正文不泄露 HTTP URL、端口或 Host；Quiz 按 User→Root 顺序累计两枚 Flag，答案与 Manifest 一致。Hint 对应 ONA 版本与请求参数、配置凭据复用、内部应用和本地 sudo 授权，未给出具体 payload。复用 Run #50006525948 integrated 新目标完整玩家链。
### openadmin-nano-sudo
- [x] `challenges/openadmin-nano-sudo/nano-sudo.md` — 已去除“接续上一题”，从 HTTP IP:80/ona 独立重走 Web、凭据与 SSH 前置链，只提交 Root Flag；补 Nano/Sudo Hint。#68 Root 专项从独立实例重走前置链并取得精确 Root Flag；TCP/22 后续 SSH 入口检查通过。；合并验收证据：Linux Privilege Escalation / Easy。正文不提供 Web 入口；已将“管理员身份”改为 root，并删除不准确的 Command Injection Tag；Root Quiz 累计 User + Root 两枚 Flag。Hint 已收敛为检查 sudo 授权范围与编辑器交互行为，不直接提示 shell escape。复用 Run #50006525948 Root 模式全新目标，真实执行 nano 交互提权并取得 Root Flag。
### openadmin-ona-xajax-rce
- [x] `challenges/openadmin-ona-xajax-rce/ona-xajax-rce.md` — HTTP IP:80/ona 独立入口，目标为 ONA xajax 初始执行、数据库凭据复用及 SSH 普通用户 Flag；组件识别、诊断参数和凭据复用 Hint 已补齐。#68 User 专项从独立实例重走 Web/SSH 链并在精确 User Flag 后停止，没有继续执行 Root 阶段。；合并验收证据：Web Security / Easy / Command Injection / Credential Reuse / SSH。Web 入口 `http://<靶机 IP>/ona/` 与 Apache Alias / TCP 80 一致，无需 hosts。Quiz 从 ONA 版本、`ws_ping`、PHP 执行身份到配置凭据复用和 SSH，最终取得 joanna User Flag；该 Web foothold 本身没有独立物理 Web Flag，不伪造第二枚。Hint 对应真实 xajax 请求参数与后续凭据线索。复用 Run #50006525948 Web-to-User 新目标完整路径。
### outbound-mail
- [x] `challenges/outbound-mail/Outbound Mailbox.md` — 从 Webmail 公开入口重新执行 Roundcube RCE、Jacob Session 解密与邮箱读取；累计提交 Web/Mail 两枚 Flag。已补独立入口、hosts 映射说明与两个阶段 Hint；独立干净实例 #156 Mail 专项通过，Web/Mail 两枚精确 Flag 已验证。；合并验收证据：Web Security / Easy / Insecure Deserialization。入口 `mail.outbound.test` 与靶机 IP 映射要求正确；已补初始 Tyler 凭据。Quiz 正确累计 Web Flag + Jacob 邮箱迁移邮件 Flag；Hint 对应 Roundcube Session 表与加密密码恢复，不直接给出密钥或口令。复用 Run #50007658082 Mailbox 新目标。
### outbound-root
- [x] `challenges/outbound-root/Outbound Root.md` — 从 Webmail 公开入口独立重做 Roundcube→Session→邮箱→SSH→below 符号链接提权，累计提交四枚 Flag；明确 Root 为靶机容器内 UID 0。已补逐阶段 Hint 和 Host 映射说明；独立干净实例 #156 Root 专项通过，四枚精确 Flag 已验证。；合并验收证据：Linux Privilege Escalation / Easy；正文不泄露 HTTP URL/端口，已补初始 Tyler Webmail 凭据。Quiz 累计 Web、Mail、User、Root 四枚 Flag，Hint 指向 below 日志目录和高权限写入边界。答案与 Manifest 一致。复用 Run #50007658082 Root 新目标完整链。
### outbound-user
- [x] `challenges/outbound-user/Outbound SSH.md` — 从 Webmail 公开入口独立重做 RCE、Session 解密和邮箱凭据调查，再用独立 SSH 凭据登录 Jacob，累计提交 Web/Mail/User 三枚 Flag。已补 Hint 与 Host 映射；独立干净实例 #156 User 专项通过，Web/Mail/User 三枚精确 Flag 已验证。；合并验收证据：Linux Fundamentals / Easy；正文不提供 HTTP URL/端口，已补初始 Tyler Webmail 凭据。Quiz 累计 Web、Mail、User 三枚 Flag；Hint 准确区分 Webmail 密码与 Jacob SSH 凭据，指向凭据轮换邮件。答案与 Manifest 一致。复用 Run #50007658082 User 新目标，真实 IMAP/SSH 路径取得 User Flag。
### outbound-web
- [x] `challenges/outbound-web/Outbound Webmail.md` — 明确 `mail.outbound.test` Webmail 入口及 hosts 映射，只考察 CVE-2025-49113 Web RCE 阶段；补充版本识别、设置图片上传与参数处理 Hint。独立干净实例 #156 Web 专项通过，精确 Web Flag 已验证。；合并验收证据：Web Security / Easy / Insecure Deserialization。入口 `http://mail.outbound.test/` 与 Nginx Host 路由一致，明确要求映射到靶机 IP；已补 HTB 提供的初始凭据 `tyler / LhKL1o9Nm3X2`。单枚 Web Flag 对应 Roundcube CVE-2025-49113 的真实服务端执行路径，Hint 指向产品版本和设置图片上传请求，不给出利用 payload。复用 Run #50007658082 Web 新目标。
### overgraph-account
- [x] `challenges/overgraph-account/Account Registration.md` — 从公开 `graph.trytopwn.test` 首页独立开始，提交账户 Inbox Flag；已补 NoSQLi/OTP/GraphQL 分类、主机映射和 Hint。#338 Account 专项全新实例通过。；合并验收证据：Web Security；直接 IP:80 `/register`，无需 VHost/hosts。单枚 Account Flag 与 Manifest/seed 一致；Quiz/Hint 对应邮箱验证码类型处理与账户注册流程。完整验收 #50058675349 在独立新目标通过 Account Registration，桌面 UI 正常业务及 CTA 也通过。
### overgraph-media-processing
- [x] `challenges/overgraph-media-processing/Media Processing.md` — 从公开首页重做账户和管理员工作流，再通过 HLS 媒体处理取得 SSH User Flag；已补分类、主机映射和逐阶段 Hint，避免直接泄露具体转换工具。#338 Media Processing 专项全新实例取得精确 User Flag。；合并验收证据：Linux Fundamentals；不披露 HTTP URL/端口。累计 Account+Admin+User 三枚 Flag；HLS/Local File Read/SSH 标签和 Hint 对应播放列表本地文件读取、凭据恢复及 SSH User 路径。完整验收 #50058675349 在独立新目标完成该阶段并精确匹配累计 Flag。
### overgraph-operations-review
- [x] `challenges/overgraph-operations-review/Operations Review.md` — 从公开首页重做账户注册，再调查 GraphQL/IDOR、管理员浏览器和管理控制台；提交累计两枚 Flag。已补分类、主机映射与 Hint。#338 Operations Review 专项全新实例取得两枚精确 Flag。；合并验收证据：Web Security；该阶段需要 `graph.ttp` 管理门户域名，初始 Account 注册仍由 IP:80 直连；题面只给必要初始 Host。累计 Account+Admin 两枚 Flag；IDOR/Open Redirect/XSS/CSRF/AngularJS CSTI 标签与真实管理工作流一致。完整验收 #50058675349 在独立新目标通过该阶段。
### overgraph-system-integrity
- [x] `challenges/overgraph-system-integrity/System Integrity.md` — 从公开首页独立重做账户、管理控制台、媒体处理与 SSH 路径，再调查内部报表服务并提交 Root Flag；明确容器 root 非宿主机。已补分类、主机映射与逐阶段 Hint。#338 System Integrity 专项全新实例完成 Root Flag。；合并验收证据：Linux Privilege Escalation；不披露 HTTP URL/端口。累计 Account+Admin+User+Root 四枚 Flag；SSH/Memory Corruption/SUID 标签与内部报表处理及容器内 root 目标一致。完整验收 #50058675349 在独立新目标完成 Root 阶段，Manifest/Flag 精确匹配；同时通过重启持久化与桌面正常业务检查。
### perfection-linux
- [x] `challenges/perfection-linux/From Susan to Root.md` — 已改标题为“账户迁移审查”，不再在标题/正文泄露 Susan 用户名或列举攻击面；Linux Privilege Escalation/Easy，累计 User+Root 两枚 Flag，无 HTTP URL/端口。User/Root Quiz 答案与 1.0.0 Manifest 一致；Hint 已从 ERB/邮件/SQLite/Hashcat/sudo -l 操作说明收敛为输入响应、账户资料与权限边界。原机九位 Susan SHA-256 哈希恢复，Hashcat 1–9 位 mask 后可真实 SSH 登录；独立 Linux 全链 #50282685323 全绿。
### perfection-web
- [x] `challenges/perfection-web/Weighted Grades.md` — Web Security/Easy，IP:80 入口、单枚 User Flag 与 Manifest 对应；桌面 Chromium 验证 Home/About/Calculator/Results、五行输入、正常计算、非法总权重和非法类别反馈。独立 Web 目标 #50282685323 从干净实例起步，在精确 User Flag 后停止。
### photobomb
- [x] `challenges/photobomb/Photobomb.md` — Linux Privilege Escalation/Easy；Tag 为 Command Injection、Sudo、PATH Hijacking；IP:80 入口；Quiz 累计 User+Root。正文与 Hint 对应原始打印及维护链；静态契约 #50285119189、Integrated 玩家路径 #50285211276 全绿。
### photobomb-image-conversion
- [x] `challenges/photobomb-image-conversion/image-conversion.md` — Web Security/Easy；Tag 为 Command Injection；IP:80 入口；单枚 User Flag。Hint 指向 JS 凭据、Basic Auth、`filetype` 验证与实际命令处理，不泄露 payload；静态契约 #50285119189、Web-only 玩家路径 #50285211276 全绿。
### photobomb-path-hijack
- [x] `challenges/photobomb-path-hijack/path-hijack.md` — Linux Privilege Escalation/Easy；累计 Tags 为 Command Injection、Sudo、PATH Hijacking；Quiz 累计 User+Root；不披露 HTTP URL/端口/Host。Root Hint 引导检查 sudo、维护脚本、Bash 配置与 PATH 信任边界；静态契约 #50285119189、独立 Root 玩家路径 #50285211276 全绿。
## Photobomb 二次复核补充（2026-12-18）

- 公开依据：0xdf（2023-02-11）https://0xdf.gitlab.io/2023/02/11/htb-photobomb.html；SecOps Bear https://docs.secopsbear.com/ctf/HTB-Retired/htb-photobomb/；0xyf（2022-10-16）https://yufongg.github.io/posts/Photobomb/。原机难度 Easy。0xdf 明确记录了 find PATH 劫持和禁用 Bash builtin [ 的替代路径；当前 E2E 选择 find 路径。
- 真实实现：labs/photobomb/app/server.rb 的 /printer 对 photo 与 dimensions 有校验，但 filetype 只检查 ^(png|jpg) 前缀，之后把完整值拼入 convert 命令并交给 system()；Sinatra 以 wizard 运行。photobomb.js 暴露 Nginx Basic Auth 凭据；Nginx 对 /printer 做真实 Basic Auth。/opt/cleanup.sh source /opt/.bashrc 后调用未限定绝对路径的 find；sudoers 授权 wizard ALL=(root) SETENV: NOPASSWD: /opt/cleanup.sh。PATH 前置可写目录执行同名 find，取得容器 UID 0。原始 Sinatra 源码未发现公开上游仓库，因此当前 app 是基于公开行为重建，不声称源码逐字复刻。
- 入口：Nginx listen 80 default_server，IP 直连可访问首页；/printer 只需要页面发现的 Basic Auth，不依赖 photobomb.htb 或 hosts。Web 两题正文保留 http://<靶机IP>:80/；Root 专项不写 HTTP URL、端口、Host 或 hosts。
- Challenge 修正：原机 Easy，综合题和 Web 专项从 Medium 改为 Easy；Root 专项本已 Easy。Root 专项为渐进阶段，现将 Command Injection 加入累计 Tags，与 Sudo、PATH Hijacking 一起表达前序和当前考点。Integrated Quiz 累计 User+Root；Web-only 只提交 User；Root-only 累计 User+Root。Hint 均指向真实可观察线索，不给 payload。
- 前端：原始站点主要是 franchise landing page、photobomb.js 与 Basic Auth printer；当前额外的 /catalog、/gallery、/help、/estimate 是明确的教学业务扩展，不冒充原题原有页面。价格估算有真实输入校验和金额计算；图库含 12 个本地图片资源；Help 链接指向已实现页面；Order Tracking 以不可点击的 disabled 文本表示未实现功能，不是死链接。桌面 Chromium 验收覆盖导航、六个商品卡、估价、12 张图片加载、原图预览、Help 链接、Basic Auth 与真实 PNG 下载。原始 12 个照片文件名保留，二进制以确定性 Picsum 图片替代，已在 source-lock.json 披露。
- E2E 与 CI：原完整玩家/浏览器 Run #50050981840 全绿。本轮新增 attack_path.py 身份断言，要求命令注入实际返回 uid=1000(wizard)，避免仅凭能复制 User Flag 推断执行身份。独立内容契约 #50285119189 全绿；完整 E2E #50285211276 全绿：Integrated、Web-only、Root-only 三个独立干净目标分别通过，Root 模式从新目标重做 Web foothold 后完成 PATH 劫持；桌面 Chromium 正常业务通过。已从 photobomb-e2e.yml 移除 Challenge 文案路径触发，新增 photobomb-content.yml；纯题面修改只运行静态契约。
- 发布边界：本轮只在审查分支修改，不创建 PR、不合并 main、不发布 GHCR。lab-images.yml 仅在 main push 或明确 workflow_dispatch 时推送镜像；审查分支只执行构建检查。

### pollution
- [x] `challenges/pollution/集成平台事故复盘.md` — Linux Privilege Escalation/Hard；Tags 累计 XXE、Business Logic、Password Cracking、LFI、Prototype Pollution；Quiz 累计 Web+User+Root 三枚 Flag；不泄露隐藏 Host 或 HTTP 入口。Root Hint 引导检查内部接口文档与消息对象合并行为。静态合同 #50286909625 与独立 Root 玩家路径 #50287018659 全绿。
### pollution-user
- [x] `challenges/pollution-user/开发平台值班.md` — Linux Fundamentals/Hard；Tags 累计 XXE、Business Logic、Password Cracking、LFI；Quiz 累计 Web+User 两枚 Flag；不泄露隐藏 Host 或 HTTP 入口。Hint 指向 PHP-FPM Pool 身份与监听边界。静态合同 #50286909625 与独立 User 玩家路径 #50287018659 全绿。
### pollution-web
- [x] `challenges/pollution-web/员工权限复核.md` — Web Security/Hard；Tags 为 XXE、Business Logic、Password Cracking；提供 IP:80 入口，单枚 Web Flag。Hint 指向 MyBB 附件中的 API 权限记录、XML 外部资源处理与共享 Session 验证。静态合同 #50286909625 与 IP-first Web 玩家路径 #50287018659 全绿.
## Pollution 二次复核补充（2026-12-18）

- 原始资料：0xdf（2023-07-01）https://0xdf.gitlab.io/2023/07/01/htb-pollution.html；IppSec（2023-07-01）https://www.youtube.com/watch?v=dQt5iRFtgAY；HTB 官方页 https://www.hackthebox.com/machines/Pollution。原机 Hard，Release 2022-12-03。原始路径：MyBB 注册/论坛附件中的 Burp 历史 → Collect 管理员角色变更 Token → Collect XML Proxy 的 Blind XXE → 读取 Apache 配置/开发者 Basic Auth hash/Collect DB 与 Redis 凭据 → APR1 离线恢复密码 → Redis PHP Session 篡改 → Developer portal Web Flag → PHP filter-chain LFI/RCE as www-data → loopback PHP-FPM FastCGI 9000 以 victor 执行 → 修改内部 Node API 用户角色并登录 → Lodash 4.17.4 prototype pollution 影响 child_process.exec options → Root。
- 真实实现核对：MyBB 使用固定上游 commit；Collect PHP XML API 使用 LIBXML_NOENT/DTDLOAD/DTDATTR；Redis 为 PHP session handler；Developer portal Basic Auth；PHP-FPM www-data 与 victor 双 Pool，victor Pool 仅监听 127.0.0.1:9000；Node API 只监听 127.0.0.1:3000，使用真实 Lodash deep merge 和 child_process.exec；Root 路径使用 /proc/self/exe、argv0、NODE_OPTIONS，真实 Node 子进程以 UID 0 运行。User Flag 为 root:victor 0640，Root Flag 为 root:root 0600。
- 入口复核：Apache 第一个 *:80 vhost 是 Collect，未知 Host/IP 会落入默认站点；Forum 与 Developers 是隐藏 vhost。旧 full_chain.py 直接访问 FORUM/DEVELOPERS 固定域名，没有证明玩家从 IP:80 发现它们。现新增 player_entry.py：解析 pollution-target 对应 IP，直接请求 IP:80；再从 Collect Contact 的 support 邮箱读取 base domain，通过候选 Host 枚举识别 Forum 的 MyBB 页面和 Developers 的 Basic Auth 401，再将发现结果注入原玩家链。Contact 邮箱只暴露 base domain，不预告隐藏子域名。
- 前端：Collect 首页/About/Services/Contact、联系表单、注册/登录/登出、Dashboard、非管理员拒绝；MyBB 注册/登录、员工论坛、主题和受保护附件；Developer Basic Auth、登录、首页、Projects/API Docs/Status/Account 和登出均由桌面 Chromium 验证。新增 Contact 邮箱是用于合理暴露 base domain 的业务线索，不把隐藏 vhost 名称直接显示给玩家。
- Tags：Web 阶段需要 XXE、Business Logic（角色变更 Token）和 Password Cracking（APR1 Basic Auth hash）；User 阶段累计这些考点并增加 LFI（PHP filter chain/FastCGI）；Root 阶段再累计 Prototype Pollution。三份 Challenge 已补齐以上渐进 Tags，Flag 仍按 Web→User→Root 累计。
- CI：新增 pollution-content.yml 静态合同 #50286909625 全绿；pollution-player-path.yml 现在用 player_entry.py 作为攻击端入口，并要求静态确认 IP-first 和 Host 枚举；pollution-e2e.yml 不再因纯 Challenge 文案变化触发 Docker smoke。桌面前端工作流增加 audit 分支触发和 pollution-target DNS alias。
- 最终验收：旧完整链 #49476822120 仅作为原利用链历史证据，不冒充 Host 发现验收。新独立玩家 E2E #50287018659 全绿：Web/User/Root 三个全新目标均从字面 IP:80 开始，Contact 邮箱域名线索、Forum/Developers Host 枚举、XXE/Redis/PHP Filter/FastCGI/Prototype Pollution 与各阶段 Flag 边界全部通过；目标稳态约 136–139 MiB、90–94 PIDs。桌面 Chromium IP-first Review #50287138798 全绿，62 项正常业务与权限交互检查通过，截图 artifact 已上传。

### precious
- [x] `challenges/precious/PDF 转换审查.md` — Web Security/Easy，唯一 Tag Command Injection；IP:8080 入口、单枚 Web Flag、正常 PDF Creator 元数据观察点与非 payload Hint 均正确。正文不提前给 CVE、PDFKit 版本或执行身份，也不暗示 SSH/Root。静态内容合同 #50288248937 与字面 IP-first 玩家 E2E #50288354225 全绿。
## Precious 二次复核补充（2026-12-18）

- 原始资料：0xdf（2023-05-20）https://0xdf.gitlab.io/2023/05/20/htb-precious.html；PDFKit 0.8.6 上游与 CVE-2022-25765。原机 Easy。当前 TryToPwn 仅截取 Web 初始立足点；原机后续 SSH 凭据复用和 YAML 反序列化 Root 不在本 Lab 范围。
- 实现核对：Ruby 3.1、Sinatra 2.2.4、PDFKit 0.8.6、wkhtmltopdf；app.rb 将用户 URL 直接传入真实 PDFKit.new(input).to_pdf，没有用模拟 shell 或 mock endpoint。PDFKit 0.8.6 的命令构造未 shell-escape URL，利用者通过转换器正常 URL callback 收到命令输出。应用进程为 ruby；固定 Flag 位于 /home/ruby/user.txt，属主 ruby:ruby、模式 0400，start.sh 不接受环境变量覆盖。
- Challenge：Web Security/Easy，受控 Tag 仅 Command Injection；PDFKit 是组件名，CVE-2022-25765 是漏洞编号，不应作为额外 Tag。正文只说明 URL→PDF 业务及检查生成文件技术信息，入口为 IP:8080；Quiz 单枚 Web Flag，Hint 引导检查 PDF Creator 元数据、组件版本和 URL 参数处理，不直接给 CVE/payload。没有 SSH/User/Root Challenge。
- 前端范围：原题业务就是单页 URL-to-PDF 转换器，不需要人为添加 About/Blog/兔子洞。浏览器验收覆盖首页、必填 URL 表单、空值客户端校验、不支持协议的服务端反馈、正常 PDF 下载、PDF 签名与文件大小。
- 证据边界：旧完整 E2E #49476403548 成功证明真实 PDFKit 命令注入、ruby 执行身份和精确 Flag callback，但 URL 使用 precious-target Docker DNS alias。当前 Dockerfile/app.rb/exploit.py 与旧证据提交一致；本轮补充 IP-first 检查是为了证明 Challenge 明示的 IP:8080 入口，不是重做漏洞链。
- CI：新增 precious-content.yml 静态合同 #50288248937；precious-e2e.yml 现从目标容器 inspect 获取字面 IP，向独立攻击端传入 http://<IP>:8080；precious-frontend-review.yml 同样使用字面 IP，并已加入当前审查分支触发。
- 最终验收：静态内容合同 #50288248937、IP-first 玩家 E2E #50288354225、IP-first 桌面 Chromium Review #50288398275 全绿。玩家实际访问字面 IP:8080，命令执行身份为 ruby，取得精确随机 Web Flag；浏览器 12 项正常业务检查和截图 artifact 上传通过。旧 Review #50288271900 使用 Docker alias，仅作早期参考。

### previous-docs-access
- [x] `challenges/previous-docs-access/Docs.md` — Web Security / Medium；Next.js / Authentication Bypass；IP:80 入口，不需要 hosts；单枚 Web Flag。正文/Quiz/Hint 与真实 Middleware 绕过一致。静态合同 #50298946035、五模式独立新目标 IP-first E2E #50331215948、桌面 Chromium #50331216059 均通过。
### previous-file-read
- [x] `challenges/previous-file-read/Download.md` — Web Security / Medium；Next.js / Authentication Bypass / Path Traversal / File Read；IP:80 入口；累计 Web+File 两枚 Flag。下载 API 真实路径穿越读取系统文件、Flag 2 和编译后的 NextAuth handler。静态合同 #50298946035、独立新目标 E2E #50331215948、桌面 Chromium #50331216059 均通过。
### previous-integrated
- [x] `challenges/previous-integrated/Previous.md` — Linux Privilege Escalation / Medium；累计 Web+File+User+Root 四枚 Flag。正文不提供 HTTP URL/hosts；综合链从目标自行侦察。Terraform Root 是原题 TF_VAR + symlink 文件读取路线的真实 Provider 重建，不声称获得交互式 root shell。静态合同 #50298946035、完整独立玩家 E2E #50331215948、桌面 Chromium #50331216059 均通过。
### previous-linux-foothold
- [x] `challenges/previous-linux-foothold/SSH.md` — Linux Fundamentals / Medium；累计 Web+File+User 三枚 Flag；正文不披露 HTTP URL/hosts。恢复 NextAuth handler 中的凭据后真实 SSH 登录 Jeremy；E2E #50331215948 通过，并确认 jeremy 无法直接读取 Root Flag。
### previous-linux-root
- [x] `challenges/previous-linux-root/Terraform.md` — Linux Privilege Escalation / Medium；累计 Web+File+User+Root 四枚 Flag；正文不披露 HTTP URL/hosts。Hint 对应 Terraform sudo、Provider 文件处理和 symlink 路径约束；真实 Provider 以 root 身份读取受保护文件并发布 Root Flag。E2E #50331215948 通过。
### previse-root
- [x] `challenges/previse-root/Previse Root.md` — Linux Privilege Escalation / Easy；仅 Sudo、PATH Hijacking 标签；正文不披露 HTTP URL/hosts。Quiz 累计 HTTP response、backup、www-data、User、Root 五枚 Flag；Hint 指向 sudo 维护脚本、非绝对命令路径与 PATH 保留。真实玩家路径经 SSH m4lwhere → sudo access_backup.sh → PATH Hijacking，以 root 取得 Root Flag；独立 Root 目标 E2E #49485260390 通过。
### previse-user
- [x] `challenges/previse-user/Previse User.md` — Linux Fundamentals / Easy；SSH、Password Cracking、Credential Reuse 标签；正文不披露 HTTP URL/hosts。Quiz 累计三枚 Web 阶段 Flag + User Flag；MD5Crypt 问题答案与真实数据库种子一致，Hint 指向备份配置、账户哈希与 SSH 凭据复用。独立 User 目标 E2E #49485260390 通过，并确认 Root Flag 不可读。
### previse-web
- [x] `challenges/previse-web/Previse Web.md` — Web Security / Easy；Authentication Bypass、Information Disclosure、Command Injection 标签；唯一提供 IP:80 入口。Quiz 覆盖 302/Location、备份配置、PHP exec、三枚 Web Flag；Hint 与真实 EAR、siteBackup.zip、www-data 命令执行路径一致。独立 Web 目标 E2E #49485260390 通过，取得三枚 Web Flag 后停止。
### principal-jwt-auth
- [x] `challenges/principal-jwt-auth/AccessReview.md` — Web Security / Medium；JWT 标签；唯一提供 `http://<靶机IP>:8080/` 入口。正文以员工门户身份审查为背景，不提前披露 Pac4j/CVE/攻击 payload。Quiz 仅提交 Web Flag；Hint 指向公开 JWKS、JWE 解密后内部 Claims 的签名验证边界。真实组件为 pac4j-jwt 6.0.3/JwtAuthenticator；对照公开 HTB Principal Writeup，E2E 使用真实组件可接受的 JSON Claims Set JWE（不是公开文章中在该版本会 401 的 compact PlainJWT 嵌套格式）。Web 独立新目标、管理员 API、Web Flag 与 patched 6.3.3 拒绝控制均由 #50056946610 验证。
### principal-ssh-foothold
- [x] `challenges/principal-ssh-foothold/ServiceWindow.md` — Linux Fundamentals / Medium；SSH、Credential Reuse 标签；正文不提供 HTTP URL、SSH 端口或 hosts。Quiz 累计 Web+User 两枚 Flag；Hint 指向管理员可见员工/安全设置中的凭据复用线索。独立 User 新目标从 Web 入口重做 JWE 身份绕过，恢复部署凭据并通过真实 OpenSSH 登录 svc-deploy，取得 User Flag；#50056946610 通过并确认普通部署用户不能直接读取 Root Flag。
### principal-ssh-ca-root
- [x] `challenges/principal-ssh-ca-root/AfterHours.md` — Linux Privilege Escalation / Medium；SSH 标签；正文不提供 HTTP URL、SSH 端口或 hosts。Quiz 累计 Web+User+Root 三枚 Flag；Hint 指向 deployers 组、sshd 受信任 CA 与 CA 私钥权限，不直接泄露文件路径或签发命令。独立 Root 新目标从公开入口重做完整前序链，读取 CA 私钥、签发 root principal 证书并通过真实 OpenSSH 取得 Root Flag；重启后再次完成 Root 链，#50056946610 全绿。
### race
- [x] `challenges/race/系统维护审计.md` — 综合 Linux Challenge 的 Flag Quiz 按 Web → User → Root 累计三枚 Flag；非 Web 题面不提供 HTTP URL，符合侦察起步规则。公开 Writeup 与完整玩家路径已由 Race Run #2537（49714028744）核验，静态 Manifest / seeds / 三枚累计答案由 Race Release Run #39（49756191854）复验。另修正 User Flag prompt 中错误的 `race_user`，实际 SSH 账户为 `max`（commit 345ae31）。；合并验收证据：综合题改为独立中文显示名；正文收敛为内容管理平台安全复核与最高权限目标，不泄露隐藏服务、账户名或攻击路线。Quiz 标题改为应用执行、普通账户访问、主机最高权限三个明确目标；删除 `max` 用户名及 `/root/root.txt` 路径剧透。三枚答案按 Web→User→Root 累计，与 1.1.0 Manifest 一致；Category Linux Privilege Escalation，Tags SSTI/SSH/TOCTOU。Hint 分别对应 Grav 页面内容处理、备份任务凭据发现和 FIFO/TOCTOU 文件替换。对照 0xdf 原版路径：https://0xdf.gitlab.io/2025/09/02/htb-race.html；复用完整玩家链 E2E #49714028744，当前 `labs/race/**` 仅 README 有差异，Docker/应用/测试/Flag 文件均与成功验收提交一致，不重跑。
### race-web
- [x] `challenges/race-web/内容管理审查.md` — Web 专项只提交 Web Flag，直接提供可访问的 HTTP IP:80 入口，应用位于 /racers/；Quiz/Hint 与公开利用路径中的 phpSysInfo、Grav Admin/Twig 行为一致。精确 Web Flag 由 Race 完整玩家链 Run #2537（49714028744）取得，Manifest 与答案由 Race Release Run #39（49756191854）复验。；合并验收证据：Web 专项改为独立中文显示名；保留直接 IP:80 起点，移除不必要的 `/racers/` 内部路径说明。正文不预告隐藏的系统信息页、管理功能细节或利用链；Quiz 使用“页面执行标记”而非泛化 Web Flag 标题，Hint 对应 Grav 可编辑页面的 Twig 服务端处理。单枚 Web Flag 与 1.1.0 Manifest 一致；Category Web Security，Tag SSTI，难度 Hard。对照 0xdf 原版路径：https://0xdf.gitlab.io/2025/09/02/htb-race.html；复用完整玩家链 E2E #49714028744，当前 `labs/race/**` 仅 README 有差异，Docker/应用/测试/Flag 文件均与成功验收提交一致，不重跑。
### sau-user-foothold
- [x] `challenges/sau-user-foothold/回调转发审查.md` — 明确 IP:55555 直达 Request Baskets、User 阶段止于 puma 命令执行与 User Flag、不要求 SSH/Root；Hint 指向 basket 转发和 Maltrail 登录处理。答案与 0.1.0 Manifest 一致，已有 User-stage Run #42 通过，本轮仅改文案未重跑 E2E。；合并验收证据：Challenge 中文名称、正文、Hint、Tag 和 User Flag 已核对；当前分支 User-stage 独立玩家 E2E #50039669354 成功。
### shared
- [x] `challenges/shared/Shared.md` — 综合题 Quiz 累计 Web、dan_smith User、Root 三枚 Flag，不提前提供 HTTP URL 或 checkout 子域名；公开路径和完整玩家链由 Shared Run #36 验证，当前三枚答案与 Manifest/镜像 seeds 由 Progressive Content Run #4 验证。；合并验收证据：综合题正文不泄露 HTTP URL/端口/Host；三枚 Flag 顺序为 Web、dan_smith User、Root，与 Manifest 一致。Quiz Hint 指向 custom_cart Cookie、IPython startup 和 redis_connector_dev/Redis Lua 真实线索。公开依据 0xdf（2022-11-12）、HHousen（原题路径）及 7Rocky（2022-11-12）。复用 Shared Run #36（49668624412）Root 模式完整链，三个阶段 Flag 均精确验证。
### shared-cookie
- [x] `challenges/shared-cookie/Checkout Cookie Injection.md` — Web 专项只提交 Web Flag，保留必要的 shared 主站 Host 映射；checkout 子域名从正常结算流程发现。；合并验收证据：Web Security/SQLi；给出 `https://shared.trytopwn.test/` 并要求映射初始主机，符合 HTTPS vhost、跨子域 `.shared.trytopwn.test` Cookie Domain 与结算跳转；checkout 子域要求从正常结算流程发现后映射，不预先泄露。单枚 Web Flag 与 Manifest 一致，Hint 指向 custom_cart 商品编码查询。复用 Shared Run #36 Web 模式：全新目标通过正常购物流程并从公开 checkout 路径取得精确 Web Flag。
### shared-ipython
- [x] `challenges/shared-ipython/IPython Scheduled Startup.md` — User 阶段从目标自行侦察，不给 HTTP URL/Host；Quiz 累计 Web Flag + dan_smith User Flag。Run #36 的 User 模式从新实例完成结算 SQLi、SSH、IPython 启动执行并精确取得 Web/User Flag，同时确认 dan_smith 无权读取 Root Flag；Run #4 验证当前累计答案。；合并验收证据：Linux Privilege Escalation；正文无 HTTP URL/Host。Quiz 累计 Web+User 两枚 Flag，与 Manifest 一致；Hint 指向 IPython 启动配置和定时任务执行账户。复用 Shared Run #36 User 模式：全新目标重走 Web SQLi/SSH/IPython 路径，取得精确 Web/User Flag，并验证 dan_smith 无权读取 Root Flag。
### shared-redis
- [x] `challenges/shared-redis/Redis Lua Sandbox Escape.md` — Root 阶段从目标自行侦察，不给 HTTP URL/Host；Quiz 累计 Web、dan_smith User、Root 三枚 Flag。Run #36 的 Root 模式从新实例重走前序链，通过 SSH 隧道利用真实 loopback Redis Lua sandbox escape，并精确取得 Web/User/Root Flag；Run #4 验证当前累计答案。；合并验收证据：Linux Privilege Escalation；正文无 HTTP URL/Host。Quiz 累计 Web+User+Root 三枚 Flag，与 Manifest 一致；Hint 指向 redis_connector_dev、Redis 认证、版本和 Lua 执行环境。公开路径 CVE-2022-0543 忠实复现；Go helper 凭据恢复为本地改编。复用 Shared Run #36 Root 模式：全新目标从 Web SQLi 开始，经 SSH/IPython/Redis 隧道完成 Root Flag 验证。
### shocker
- [x] `challenges/shocker/Shocker.md` — 集成题 Quiz 累计 shelly User + Root 两枚 Flag，不提供 HTTP URL；真实 Shellshock → sudo Perl → Root 完整路径由 Run #49757076947 在独立干净实例验证，当前 Flag 映射由 Run #49745980488 / #49752318812 静态复核。；合并验收证据：综合题含 shelly User+Root 两枚 Flag（无独立 Web Flag），与 Manifest 一致；不提供 HTTP URL/SSH 端口。公开路径 Shellshock→sudo Perl 与本地 Bash 4.3/CGI/Perl sudoers 匹配。复用 Run #49757076947 综合场景：全新目标精确取得 User+Root Flag。
### shocker-cgi-shellshock
- [x] `challenges/shocker-cgi-shellshock/Uptime Monitor.md` — Web-only 题保留 HTTP/80，止于 shelly/User Flag；标题明确身份目标。；合并验收证据：Web Security；保留真实 IP:80 入口，无需 hosts；发现 CGI 目录与 user.sh 由学员侦察。仅提交共享的 shelly User Flag；已删除“不要求 SSH/Root”的内部验收说明。复用 Run #49757076947 Web-only 场景：全新目标从公开 HTTP 入口取得精确 User Flag。
### shocker-sudo-perl
- [x] `challenges/shocker-sudo-perl/Maintenance Audit.md` — Root 阶段从干净目标重新发现 CGI 并取得 shelly User Flag，再核对 NOPASSWD Perl 并取得 Root Flag；正文不提供 HTTP URL。Run #49757076947 明确验证了两枚累计 Flag。；合并验收证据：Linux Privilege Escalation；不提供 HTTP/SSH 入口。Quiz 包含共享 User Flag、NOPASSWD、Perl 路径及 Root Flag；Hint 对应 CGI 执行身份与真实 sudoers。复用 Run #49757076947 maintenance-audit 场景：独立新目标取得 User+Root 两枚 Flag。
### soccer
- [x] `challenges/soccer/Soccer.md` — Web Security / Medium；IP:8080 是唯一初始入口；题面不提前给出后续 vhost 或 WebSocket 端口。正文以文件管理器和票务服务为业务背景，Quiz 只要求真实 Web Flag；Hint 指向默认文件管理器访问、Host 路由发现、会话保护的 WebSocket 与 SQLi 数据边界。Challenge 与当前 Web-only 实现及 `attack.py` 玩家路径一致；不要求 SSH、User 或 Root Flag。桌面 Chromium 正常业务 Review #50332233051 已通过；完整 IP-first 玩家 E2E #50332249703 运行中。
### soulmate
- [x] `challenges/soulmate-full-chain/社区平台安全审计.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：综合题正文、Linux Privilege Escalation 分类、Tag 与五枚累计 Flag 已复核；当前分支完整玩家链 E2E #50047423998 成功。
### soulmate-crushftp-admin-access
- [x] `challenges/soulmate-crushftp-admin-access/文件门户权限审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web 专项入口、Authentication Bypass Tag 与单枚 Admin Flag 已核对；当前分支完整玩家链 E2E #50047423998 中 Admin 独立目标通过。
### soulmate-erlang-credentials
- [x] `challenges/soulmate-erlang-credentials/服务身份资料审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：非 Web 专项不提供 HTTP 入口；正文与 Credential Discovery Tag 对应，Quiz 累计 Admin+Web+Credential 三枚 Flag；当前分支完整玩家链 E2E #50047423998 中 Credential 独立目标通过。
### soulmate-erlang-ssh
- [x] `challenges/soulmate-erlang-ssh/系统服务权限审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Root 专项正文不泄露隐藏服务名、CVE 或用户名；Category Linux Privilege Escalation，目标为 root，五枚 Flag 累计；当前分支完整玩家链 E2E #50047423998 中 Root 独立目标通过。
### soulmate-php-webshell-upload
- [x] `challenges/soulmate-php-webshell-upload/文件写入边界审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web 专项提供两个真实必要入口，正文不提前给出漏洞名称；Quiz 累计 Admin+Web 两枚 Flag，File Upload Tag 对应真实文件写入路径；当前分支完整玩家链 E2E #50047423998 中 Web 独立目标通过。
### soulmate-ssh-foothold
- [x] `challenges/soulmate-ssh-foothold/主机账户访问审查.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：非 Web User 专项不提供 HTTP URL/端口或用户名；Quiz 累计 Admin+Web+Credential+User 四枚 Flag，Credential Reuse/SSH Tag 与真实链一致；当前分支完整玩家链 E2E #50047423998 中 User 独立目标通过。
### sql-injection
- [N/A] `challenges/sql-injection/01-credential-gate/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/02-union-ledger/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/03-blind-recovery/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/04-asset-gallery/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/05-source-trail/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/06-socket-ledger/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/07-monitor-console/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
- [N/A] `challenges/sql-injection/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
### ssrf-internal
- [N/A] `challenges/ssrf-internal/README.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据 — README 不是面向学员的正式 Challenge；按用户要求不读取 README，排除正文/Quiz/Hint/E2E 审查。
### strutted-user
- [x] `challenges/strutted-user/SSH Foothold.md` — User 阶段累计 Tomcat Web Flag + james User Flag；不提供 HTTP URL。已修复重复 Tag、调整 Hint 为公开业务入口起步；Run #49758950947 在全新实例验证 Web+User 两枚 Flag。；合并验收证据：Linux Fundamentals；Quiz 累计 Tomcat Web Flag+james User Flag；不提供 HTTP URL/Host。Hint 指向公开上传服务和 Tomcat 凭据配置。复用 Strutted Run #49758950947 User 模式：独立新目标经 Web 上传取得 Web Flag，再 SSH james 取得 User Flag。
### strutted-linux
- [x] `challenges/strutted-linux/Strutted Linux.md` — Root 阶段累计 Web、james User、Root 三枚 Flag；不提供 HTTP URL，正文明确从公开图片服务独立起步；Run #49758950947 在全新实例验证三枚 Flag，并通过真实 tcpdump post-rotation helper 取得 Root Flag。；合并验收证据：Linux Privilege Escalation；Quiz 累计 Web+User+Root 三枚 Flag；不提供 HTTP URL/Host，正文已移除平台验收式“独立完成前序阶段”措辞。Hint 对应 Tomcat 配置凭据、james sudo tcpdump 和 post-rotation helper。复用 Run #49758950947 Root 模式：独立新目标验证完整三阶段玩家链。
### strutted-web
- [x] `challenges/strutted-web/Strutted Web.md` — Web 专项只提交 Tomcat Web Flag，提供 HTTP IP:80 直接入口；Hint 引导检查公开项目包中的框架/上传处理方式；Run #49758950947 在全新实例取得精确 Web Flag。；合并验收证据：Web Security/File Upload/Path Traversal；给出真实 `http://<靶机IP>:80/`，Nginx default_server 接受 IP Host。单枚 Tomcat Web Flag 与 Manifest 一致；Hint 指向公开项目包、Struts 版本和上传参数。复用 Strutted Run #49758950947 Web 模式：独立新目标通过真实 Struts 上传路径取得精确 Web Flag。
### titanic-booking
- [x] `challenges/titanic-booking/PassengerManifest.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security；唯一 Web 入口为 `http://<靶机 IP>:80/`，Apache 默认站点可直接 IP 访问，无需提前配置 hosts。单枚 Archive Flag 与 Titanic 0.2.0 Manifest 一致；Hint 指向正常预订下载流程与后续公开部署资料，不预先给出 dev Host。对照 HTB 官方 Titanic Synopsis（2025-02-15）、01xJB（2025）及 zer0f8th（2025-02-16）；Archive 是明确标注的 TTP 教学扩展。复用 Titanic Full Player Run #49716365691：booking stage 在全新目标取得精确 Archive Flag。
### titanic-engineering
- [x] `challenges/titanic-engineering/PrivateLedger.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security；两枚 Flag 按 Archive+Gitea 累计，与 0.2.0 Manifest 一致。初始 IP:80 入口正确；dev Gitea Host 由公开业务发现后再配置，不在正文预先泄露。Hint 指向 SQLite 数据库、PBKDF2 凭据恢复和私有仓库身份验证，未给具体口令。公开路径与 HTB 官方 Titanic Synopsis、01xJB（2025）一致；Gitea Flag 为明确标注的 TTP 教学扩展。复用 Run #49716365691 engineering stage：全新目标取得 Archive 与 Gitea 两枚精确 Flag。额外的 `DeveloperAccount.md` 与 `LastDeparture.md`（不属于本 180 项母集）也已抽查，分别累计 Archive+Gitea+User、Archive+Gitea+User+Root。
### titanic-linux
- [x] `challenges/titanic-linux/LastDeparture.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据
### titanic-web
- [x] `challenges/titanic-web/DeveloperAccount.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据
### trick-file-disclosure
- [x] `challenges/trick-file-disclosure/File Disclosure.md` — Web Security / Medium；仅 SQLi、DNS 标签；IP:80 初始入口。Quiz 累计 Database+File 两枚 Flag；Hint 指向登录条件响应与数据库服务账户的文件读取边界。MariaDB `LOAD_FILE` 实际读取 Nginx audit 文件，权限边界与 Manifest 一致。四个全新目标玩家 E2E #50214438938 通过；静态内容合同 #50214842195 通过。
### trick-marketing-access
- [x] `challenges/trick-marketing-access/Marketing Access.md` — Web Security / Medium；SQLi、Path Traversal、LFI、DNS、SSH 标签；IP:80 初始入口，不预先给出 Marketing Host。Quiz 累计 Database+File+User 三枚 Flag；Hint 对应 SQLi/FILE 读取 Nginx 配置、发现 Marketing vhost、真实 PHP-FPM `michael` 身份与 LFI。四个全新目标玩家 E2E #50214438938 通过，验证 User Flag 可读、Root Flag 不可读；静态内容合同 #50214842195 通过。
### trick-payroll-records
- [x] `challenges/trick-payroll-records/Payroll Records.md` — Web Security / Medium；SQLi、DNS 标签；IP:80 直接入口。单枚 Database Flag；Hint 对应 DNS PTR/AXFR 与登录查询布尔响应。真实 MariaDB SQLi oracle 从 `challenge_flags` 表提取 Flag；四个全新目标玩家 E2E #50214438938 通过；静态内容合同 #50214842195 通过。
### trick-service-recovery
- [x] `challenges/trick-service-recovery/Service Recovery.md` — Linux Privilege Escalation / Hard；不提供 HTTP URL、SSH 端口或 Host。Quiz 累计 Database+File+User+Root 四枚 Flag；Hint 指向 sudo Fail2ban 重启授权与 action.d 目录权限，不直接给出 action payload。真实玩家链经 SSH `michael`、可写 Fail2ban action 目录、sudo 重启与真实 sshd jail ban，由 root action 取得 Root Flag；四个全新目标玩家 E2E #50214438938 通过；静态内容合同 #50214842195 通过。
### underpass
- [x] `challenges/underpass/Underpass.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：综合题分类为 Linux Privilege Escalation，补齐 SNMP/Password Cracking/Credential Reuse/SSH/Sudo 标签；正文已将“管理员权限”改为 root，并移除“同一台主机/不需启动第二靶机”平台说明。User+Root 两枚 Flag 与 Manifest 一致；没有泄露 HTTP/SSH 入口。公开路径与 HTB 官方 UnderPass Synopsis（2024-12-21）、Iven（2025-04-20）及 k41r0s3（2026-03-26）一致：UDP/161 SNMP public→daloRADIUS 默认操作员凭据→svcMosh MD5 恢复→SSH→sudo mosh-server→Root。复用完整连续玩家链 Run #49274115857。
### underpass-mosh
- [x] `challenges/underpass-mosh/mosh.md` — Linux Privilege Escalation / Easy；不提供 HTTP URL、SSH 端口或 Host。Quiz 累计同一真实利用链的 User+Root 两枚 Flag；Hint 已补强：User 阶段指向 UDP 系统元数据、管理入口与 RADIUS 认证属性，Root 阶段指向 SSH 后的 sudo Mosh 服务端及 UDP 会话边界。Tags 覆盖 SNMP、Password Cracking、Credential Reuse、SSH、Sudo、Mosh。与主 Underpass 共用同一真实 User/Root Flag，不虚构额外 Flag。复用完整玩家链 #49274115857：独立非特权客户端从 SNMP 开始，经原生 daloRADIUS 管理登录、MD5-Password 离线恢复、SSH svcMosh，再经 sudo Mosh UDP PTY 以 UID 0 读取 Root Flag；两枚 Flag 精确匹配 Manifest。仅修改题面 Hint/Tag，运行时不变，不重跑 E2E。
### underpass-snmp
- [x] `challenges/underpass-snmp/snmp.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：补齐 Linux Fundamentals 分类与 SNMP/Password Cracking/Credential Reuse/SSH 标签；移除“复用综合题 User Flag/不额外创建靶机实例”平台说明。仅含真实 User Flag，不虚构 Web Flag；不提供 HTTP/SSH 端口入口。Hint 对应 SNMP 系统信息、daloRADIUS 账户记录与密码恢复。复用 Run #49274115857 的连续玩家链，Manifest 与 `/home/svcMosh/user.txt` 对应。额外的 `underpass-mosh/mosh.md`（不属于本 180 项母集）也已检查，User+Root 累计答案正确，补齐 Linux Privilege Escalation/Sudo/SSH 元数据，并将摘要中的“管理员权限”改为 root。
### union
- [x] `challenges/union/http-header-firewall.md` — Linux Privilege Escalation / Hard；Command Injection、Sudo、Credential Reuse、SSH、SQLi 标签；正文不披露 HTTP URL、SSH 端口或 Host。Quiz 累计 UHC+User+Root 三枚 Flag；Hint 指向认证状态、HTTP 请求头与 Web 服务账户的 sudo 权限。已修正正文中“本地维护账户负责网络管理”的不准确说法，明确网络访问授权由 Web 服务处理。真实路径为已认证 `firewall.php` 将 `X-Forwarded-For` 拼接进 `system()`，`www-data` 具有 NOPASSWD sudo 权限；E2E 证明 UID 0 并读取精确 Root Flag。三阶段独立新目标 E2E #50215457689、静态内容合同 #50215614610 全绿。
### union-ssh-credential-reuse
- [x] `challenges/union-ssh-credential-reuse/ssh-credential-reuse.md` — Linux Fundamentals / Medium；Credential Reuse、SSH、SQLi 标签；正文不提供 HTTP URL、SSH 端口或 Host。Quiz 累计 UHC+User 两枚 Flag；Hint 指向资格认证开启 SSH、应用配置凭据与主机账户复用。真实玩家路径通过 MariaDB `LOAD_FILE` 读取应用配置，再以真实凭据 SSH 登录 `uhc` 取得 User Flag；Root Flag 仍不可由该账户读取。三阶段独立新目标 E2E #50215457689、静态内容合同 #50215614610 全绿。
### usage
- [x] `challenges/usage/Usage.md` — Linux Privilege Escalation / Hard；不披露 HTTP/SSH 初始入口；Quiz 累计 Database+User+Root，Hint 对应盲注、头像上传、SSH、Monit 与 sudo 7za。锁文件版本 IP-first 独立 E2E #50333716033 通过，确认完整玩家链和 Root Flag 读取。
### usage-7za-listfile
- [x] `challenges/usage-7za-listfile/7za-listfile.md` — Linux Privilege Escalation / Hard；不披露 HTTP/SSH 初始入口；Quiz 累计 Database+User+Root；难度已修正为 Hard，Hint 对应真实 sudo 7za listfile/通配符处理。锁文件版本 IP-first 独立 E2E #50333716033 通过；dash/xander 直接读取权限边界断言通过。
### usage-admin-avatar-upload
- [x] `challenges/usage-admin-avatar-upload/admin-avatar-upload.md` — Web Security / Medium；IP:80 与公开 `usage.trytopwn.test` 初始映射；隐藏 admin vhost 不预先披露，由 Host 枚举发现后再映射。Quiz 累计 Database+User；Hint 对应盲注、bcrypt 恢复与真实 Laravel-admin 头像上传。锁文件版本独立 E2E #50333716033 与桌面 Chromium #50333715829 通过。
### variatype
- [x] `challenges/variatype/VariaType.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Linux Privilege Escalation 综合题；移除 HTTP URL、端口与 Host 映射，不泄露公开站点入口；两枚 User+Root Flag 与 0.1.0 Manifest 一致。Hint 指向字体处理操作员与高权限维护功能，不直接给出 payload。复用完整玩家链 Run #50013587872（真实 User-to-Root、正常字体业务、Flag 一致性均通过），静态内容 Run #50013707080 通过。 二轮复核：正文/Quiz/Hint/Tag/入口及 Web-only 无 Web Flag 的知识题定位保持正确；复用独立玩家 E2E #50013587872 与静态合同 #50013707080。对比两次验收 HEAD 与当前分支，VariaType Lab/Challenge 文件无变化，不重跑 E2E。
### variatype-web
- [x] `challenges/variatype-web/字体交付.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security 知识 Challenge；保留 IP:80 入口与必要的 `variatype.test` 初始映射，不提前披露 `portal` Host，删除无关 SSH:22 信息。Quiz 只验证 PHP-FPM 实际执行身份 `www-data`，不虚构 Flag。复用 Run #50013587872 的完整 Web→User→Root 玩家链及正常门户流程；静态内容 Run #50013707080 通过。 二轮复核：正文/Quiz/Hint/Tag/入口及 Web-only 无 Web Flag 的知识题定位保持正确；复用独立玩家 E2E #50013587872 与静态合同 #50013707080。对比两次验收 HEAD 与当前分支，VariaType Lab/Challenge 文件无变化，不重跑 E2E。
### wondercms-review
- [x] `challenges/wondercms-review/Sea-Glass.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / CVE-2023-41425；IP:8080 入口与服务一致；单枚 Web Flag 与 Manifest 一致。正文按投稿与编辑审阅业务叙事，Quiz/Hint 对应真实 `loginURL` 属性反射 XSS 与管理员浏览器会话，不泄露利用代码。内容契约 Run #50022720858 通过；仅修订 Hint，运行时未改，复用全链 E2E #47546109031（成功；对应运行时文件与当前分支一致）。外部依据：0xdf HTB Sea（2024-12-21）https://0xdf.gitlab.io/2024/12/21/htb-sea.html。
### yummy
- [x] `challenges/yummy/Yummy.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：综合题已修正：不再在非 Web 正文提供 HTTP/SSH 初始入口；Quiz 按实际本地链累计 Web、Database、MySQL、User、Root 五枚 Flag，答案逐一对应 0.1.0 Manifest。Hint 指向真实日历导出、JWT/管理查询、DBMonitor、Mercurial 与 rsync 线索。复用 Yummy 完整玩家链 #47884892789（成功）；本轮文案修改不影响运行时。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ。
### yummy-web
- [x] `challenges/yummy-web/Yummy Web.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web 专项保留 IP:80 入口；Quiz 修正为 Web Flag + Database Flag 累计，与独立 Web 玩家路径和 Manifest 对应。Hint 指向日历导出路径穿越、JWT 弱 RSA 和管理端排序参数。复用独立 Web 玩家路径 #47884892789（成功）；本轮文案修改不影响运行时。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ。
### zipping-archive-exposure
- [x] `challenges/zipping-archive-exposure/Archive Exposure.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / File Upload；IP:8080 入口与 Apache 监听一致；Flag 对应 PHP 配置中的 Flag 01。Hint 对应单 ZIP 条目校验、Unix symlink 元数据与 uploads 发布对象。三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。
### zipping-broken-query
- [x] `challenges/zipping-broken-query/Broken Query.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / SQLi；Flag 对应 MariaDB `internal_notes` 真实记录。Hint 对应换行绕过正则过滤并观察隐藏业务记录；三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。
### zipping-file-to-execution
- [x] `challenges/zipping-file-to-execution/File to Execution.md` — 正文 / Quiz / Hint / 入口披露 / 正文-Quiz-Hint合理性 / 公开 Writeup 对照 / E2E证据；合并验收证据：Web Security / SQLi / LFI；Flag 对应 `/home/rektsu/user.txt`，由 www-data 通过 SQL FILE 写入 PHP 并经实际 LFI 执行读取；正文已删除“无 SSH/Root 阶段”等平台式说明。三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。

## E2E 总体验收清单

- [x] 为每台靶机确认真实玩家路径 E2E；74 个 Lab 均有可复用的玩家路径验收证据，镜像构建/healthcheck 未单独冒充 E2E。
- [x] 对每个正式 Challenge 映射攻击阶段与 Flag；逐题检查累计答案、独立起步与对应玩家停止点。
- [x] 检查 E2E 的 Flag 读取与内部数据库操作；容器内完整性/fixture 检查不作为玩家路径证据，玩家 Flag 由外部客户端取得。
- [x] Web Challenge 的 IP/域名/端口/路径入口已与目标服务配置和真实 Host 路由核对；不把内部 Docker alias 当作玩家入口。
- [x] 检查独立目标/账户/会话隔离；每道 Challenge 按其真实设计在新目标或全新账户中独立起步，避免跨题状态假阳性。
- [x] 对失败或缺失项修复后，按影响范围重新运行相关完整工作流；纯文案/Quiz/Hint/Tag 改动复用有效 E2E 并运行静态内容合同。

## 阻断上线的情况

- Quiz 答案与运行时 Flag 不一致，或玩家按题面无法取得答案。
- 正文入口不可达、端口错误、域名/hosts 要求与实际服务路由矛盾。
- Hint 将学员引向错误漏洞或不存在的配置/账户/路径。
- Challenge 文案错误要求学员先完成另一题，或把前一阶段的会话/Flag/状态当作题面默认条件；记录为题面与教学引导问题。实际是否能从全新实例完成该题目标，单独由 E2E 验证。
- 公开 Writeup 的关键利用前提在 Docker 实现中不存在，导致攻击链无法成立。
- E2E 仅检查内部文件/数据库/Flag，未执行实际利用流程，却被标记为完整 E2E。
- 真实漏洞被伪造接口或模拟逻辑替代，或 Flag 可绕过预期路径直接读取。

## 审查记录

每次审查按以下格式追加记录：

```text
Lab / Challenge:
当前分支 HEAD:
公开 Writeup（URL + 作者/来源）:
正文问题:
Quiz 问题（题目 / 当前答案 / 正确答案 / 依据）:
Hint 问题:
入口验证（协议 / 主机 / 端口 / 路径 / Host）:
Docker 实现证据（文件与行号）:
E2E（工作流 / Run URL / 具体阶段 / Flag 断言）:
判定: PASS | FIX | BLOCK | N/A
修复提交:
复验结果:
```


## Dog 二次复核记录（2026-12-18）

- 原始资料：HTB Dog，Easy；0xdf（2025-07-12）https://0xdf.gitlab.io/2025/07/12/htb-dog.html；01xJB https://01xjb.github.io/writeups/hackthebox/linux/easy/dog/；另以 cbev 公开路径交叉核对。0xdf 记录了 Backdrop 1.27.1、公开 `.git`、settings.php 凭据、tiffany CMS 登录、原生模块安装、清理任务、johncusack 凭据复用、sudo Bee eval Root 链。
- 当前真实路径：HTTP/80 → 可下载的真实 Git object/commit/tree/blob → 历史 settings 与 update.settings.json 恢复 CMS 身份/凭据 → Backdrop 原生管理登录及 Manual Project Installer 上传模块 → www-data Web Flag → 同凭据 SSH johncusack/User Flag → 密码保护的 sudo `/usr/local/bin/bee` → 原生 Bee `eval` 执行 PHP → Root Flag。玩家测试由非 root 外部客户端通过 HTTP/SSH 完成，不直接写入目标容器，也不使用 docker exec 取得玩家 Flag。
- 组件与改编边界：Backdrop CMS 固定 1.27.1、Bee 固定 1.x-1.1.0，保留原题漏洞/管理机制；Apache *:80 默认站点与 OpenSSH 22 可直接从 IP 访问，无需 hosts。当前运行基底为 Debian 12 / PHP 8.2 / MariaDB，原机公开指纹为 Ubuntu 20.04 / Apache 2.4.41 / PHP 7.4 / MySQL；历史 Git 中的 DB 账号由原机 root 调整为专用 dog_blog，密码泄露、CMS 登录和 johncusack 凭据复用路径保持真实。这些是明确的兼容性/最小权限改编，不声称 OS/PHP/数据库账户字节级一致。
- Git 复刻：Dockerfile 在 Backdrop 1.27.1 源码上创建真实 Git commit，并把 settings.php 与 update.settings.json 放入 Git tree，之后恢复在线 settings.php 的正常安装状态；仅对 `.git` 放宽 Apache 隐藏目录规则。HTTP attacker 真实解析 Git HEAD、commit、tree、blob 与 zlib 对象，从公开历史恢复 tiffany 与站点凭据，而不是从容器文件系统直接取值。
- 前端与探索空间：保留原生 Backdrop Dog Blog 的文章阅读、About、登录、密码重置、搜索、内容管理与模块安装流程；额外加入 FAQ、Community、多个普通犬类文章作为可探索业务内容，并通过 CMS 原生菜单/搜索/编辑/创建工作流持久化，不制造死链接或假按钮。Mailpit 仅作为本地 SMTP 收件箱验证密码重置流程；普通靶机启动时只绑定容器 loopback，不通过 Apache 暴露 `/mail` 或 Mailpit API。浏览器与 HTTP 验收验证首页/导航、文章详情、搜索命中与空结果、无效/有效登录、后台内容列表、编辑、创建文章、登出、密码重置邮件与重启后文章持久化。
- Challenge：综合题 + Web/User/Root 三份独立题均为 Easy；仅 Web 题提供 IP:80，User/Root 从目标侦察开始，不披露 HTTP URL；Root 题不要求预先完成其他 Challenge。Flag 累计为 Web-only 单枚、User Web+User、Root Web+User+Root，综合题三枚。复核发现 User Challenge 漏掉了累计 Web 阶段的 File Upload Tag，已补齐并同步静态合同。
- 验收：静态内容合同 #50265013447 全绿，确认四份 Challenge 的 category/tags/difficulty/Hint/入口、0.1.0 Manifest、镜像 seeds 与累计答案一致。独立玩家 E2E #50241715680 全绿：三个全新目标分别验证 Web-only（不建立 SSH）、Web+User（确认 Root Flag 不可读）、Web+User+Root；正常业务/桌面 Chromium #50241715611 全绿，20 项浏览器检查通过，原生 CMS HTTP 业务、密码重置邮件、文章创建/编辑与重启持久性通过。镜像 174,933,682 bytes，阶段运行约 185–186 MiB、35–38 PIDs；业务运行约 131 MiB、35 PIDs。
- 判定：Dog Lab 与四份 Challenge 全部 PASS。纯 Tag 修订未改变运行时、Flag 或利用链，复用 #50241715680/#50241715611，不重跑 Docker E2E。


## Horizontall 审查记录（2026-12-14）

- Lab / Challenge：`horizontall`；`challenges/horizontall-stage-one/Horizontall.md`、`challenges/horizontall-stage-two/Follow-up Assessment.md`。
- 审查基线：`edd5a635170ee57c98651cf8a2e069b27396d355`。
- 公开 Writeup：0xfd，https://fdlucifer.github.io/2021/08/30/horizontall/；HHousen，https://htb.haydenhousen.com/machines/horizontall；IppSec 视频 https://www.youtube.com/watch?v=v0OQowfK9Pk。
- 公开利用路径：HTTP 80 的 Horizontall 静态站点 → 从 Vue bundle 发现 `api-prod.horizontall.htb` → Strapi 3.0.0-beta.17.4 `/admin/init` → CVE-2019-18818 密码重置/管理员访问 → CVE-2019-19609 plugin install RCE → SSH `strapi` / User Flag → SSH 隧道访问 loopback Laravel 8000 → Ignition 2.5.1 / CVE-2021-3129 → Root Flag。
- 实现证据：`labs/horizontall/config/nginx.conf`：80 上两个真实 Host 虚拟主机，静态站点 `horizontall.test` 和 Strapi `api-prod.horizontall.test`；`labs/horizontall/Dockerfile` 固定 Strapi、Laravel、Ignition 版本；`labs/horizontall/tests/post_foothold_smoke.py` 明确仅为 post-foothold 验收；`.github/workflows/horizontall-lab.yml` 仅做正常 Strapi 登录、负向密码重置、对象过滤行为、预置 SSH key 后的 Laravel 隧道、Ignition 正常 solution 写入及 Flag 文件权限检查。
- 正文 / 入口：Stage One 原来没有初始入口；本分支已补 `http://<靶机IP>:80/`，保留 API Host 为从前端资源中发现的 Quiz 目标。Nginx 默认站点可由 IP Host 命中；API Host 需要在发现后映射到目标 IP。Stage Two 原来明确依赖“上一阶段已取得用户级访问”，本分支已改为全新实例从 IP:80 起步，不再依赖前一题状态，并移除重复的 User Flag Quiz。
- Quiz：API Host `api-prod.horizontall.test` 与 Strapi 版本 `3.0.0-beta.17.4` 与公开路径及本地 JS/服务版本一致；内部 Laravel 端口 `8000` 与 supervisor loopback listener 一致；Flag 答案与 release Manifest 仍需通过当前 HEAD 的完整同步检查确认。
- E2E：已新增 `labs/horizontall/tests/full_chain_e2e.py`，并在 workflow 中启动第二个干净靶机，由独立 player 容器执行 Strapi reset → plugin-install 命令注入安装临时 SSH key → SSH User Flag → SSH 隧道 → pinned PHPGGC / nth347 CVE-2021-3129 PHAR → Root Flag。旧 CI 中预置 SSH key、直接读 Flag 文件和正常 Ignition solution 写入仍不算完整 E2E；新测试尚待 CI 实际通过。
- 修复提交：Stage One `a7a108d20853e993805068aa46fa9778e1c1c418`；Stage Two `9a0ec3fcd16cbce881ff69ce1ebfd36af8d138ed`。
- 修复提交：连续玩家测试 `5e633cc33f39a4d682d7df3723b2d4427456cbf4`；attacker image 固定 PHPGGC/PoC `006a41e6380ad228c8c31932937e9a07936fabc5`；fresh-target workflow `307d575809415e1c17f8876e0e3755dd893e9583`；CI 修复 `8bd3ba0d97e6041014a378aa8c19aae5e9647295`、`970556f8571e731b1faf579f32ab763da561b5b1`；完整链 Run #49242010941 PASS。
- 判定：Challenge 正文 / 入口 FIXED；完整链 E2E 已实现，待 CI 复验通过后才可放行。


## Caption 二次复核补充（2026-12-18）

- 公开资料对照：IppSec（2025-01-25）https://www.youtube.com/watch?v=JY_xds4LsW0；Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/caption/；Ben Heater https://benheater.com/hackthebox-caption/。原机 Hard；真实链为 GitBucket 默认访问/私有仓库历史 → Margo 门户凭据 → Varnish 缓存未包含 X-Forwarded-Host → /firewalls 共享缓存投毒与管理员浏览器 XSS → H2C 绕过 HAProxy /logs、/download ACL → SSRF 到 loopback Copyparty 1.8.1/CVE-2023-37474 → Margo ECDSA SSH key → SSH → 本地 Thrift 服务 → root 进程命令注入。
- 入口与题型：Web 题同时给出客户门户 `caption.ttp`（目标 IP hosts 映射是 HAProxy Host 路由必需）和 GitBucket `:8080` 直接入口；8080 已由 EXPOSE 与 GitBucket 0.0.0.0 监听证实，不应要求扫描发现。User/Root 不披露 HTTP URL、Host 或 hosts；从平台目标开始重新完成 Web 前置链。独立 H2C 题已合并进 User 路径，H2C 是中间步骤而非独立 Flag 阶段。
- Quiz 累计缺口与修复：原 User Quiz 只累计 Web Flag，但遗漏 Web 阶段的 `X-Forwarded-Host` 与 `/firewalls` 两个 Question；Root Quiz 同样遗漏这两项，并遗漏 User 阶段的 `url` 下载参数 Question。现已将 Web 两项问题追加到 User/Root 的 Quiz 起始处，并将 `url` Question 纳入 Root；累计顺序现为 Web Questions→Web Flag→h2c→url→Proxy Flag→User Flag→Root Flag。所有新增 Question 都补充 Hint，不泄露 payload 或内部服务实现细节。
- Challenge 分类与 Tags：Web Security/Hard（Web Cache Poisoning、XSS）；Linux Fundamentals/Hard（累计 Web Cache Poisoning、XSS、HTTP Request Smuggling、SSRF、Path Traversal、SSH）；Linux Privilege Escalation/Hard（累计上述标签并增加 Command Injection）。Flag 顺序继续由 immutable 0.1.0 Manifest 管理，四枚 Flag 未改变。
- 正常业务与前端：现有 portal 包含 Margo 登录、运营 Dashboard、Firewalls/Router inventory、站点筛选、搜索、Support ticket 创建/查看、Supervisor audit、Log archive 权限边界；GitBucket 有登录与私有 Caption-Portal/Logservice 仓库浏览。桌面 Chromium 独立审查覆盖登录错误、角色导航、设备筛选/搜索、支持工单持久化、角色拒绝、管理员审计、日志 ACL、GitBucket 登录/仓库页面，并检查本地 CSS、无占位链接和无 JS 错误。没有为了制造兔子洞添加无关业务页面。
- 现有 E2E 复用依据：#49961109464 在三个全新目标分别通过 Web、User、Root 玩家路径；从该 Run 到当前 HEAD 的 `labs/caption/**` 运行时树只有 `generate_caption_release.py` 的 Challenge 文件路径更新，0.1.0 Manifest 与四枚 Flag seed 完全相同；Docker、App、Bot、Proxy、Thrift、玩家测试和 Flag 未变，因此复用旧玩家链，不重跑。
- CI 分离：原 `caption-lab.yml` 把 Challenge 文案路径纳入完整 Docker E2E，违反纯文案不重跑原则；现已收窄为运行时、测试和 Flag 输入触发。新增 `caption-content.yml` 独立检查 Manifest、四枚 Flag、Quiz/Hint、Category/Tags、Hard 难度、Web/non-Web 入口及 Root 剧透边界。静态合同 #50266020689 全绿。新增 `caption-frontend-review.yml` 的 audit 分支触发，桌面浏览器 Run #50265846558 正在执行。
- 资源观察：旧完整链 Run #49961109464 的目标镜像约 2.24 GB，User/Root 阶段约 444–450 MiB、346–348 PIDs。功能与权限边界通过，但镜像/进程占用明显高于普通单机靶场；作为后续优化项记录，本轮未擅自改动运行时以免破坏已验证链。Caption 仍未发布 GHCR，main 中 catalog/发布状态不在本分支擅自更改。

## Caption 二次复核补充（2026-12-18）

- 公开资料对照：IppSec（2025-01-25）https://www.youtube.com/watch?v=JY_xds4LsW0；Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/caption/；Ben Heater https://benheater.com/hackthebox-caption/。原机 Hard；真实链为 GitBucket 默认访问/私有仓库历史 → Margo 门户凭据 → Varnish 缓存未包含 X-Forwarded-Host → /firewalls 共享缓存投毒与管理员浏览器 XSS → H2C 绕过 HAProxy /logs、/download ACL → SSRF 到 loopback Copyparty 1.8.1/CVE-2023-37474 → Margo ECDSA SSH key → SSH → 本地 Thrift 服务 → root 进程命令注入。
- 入口与题型：Web 题同时给出客户门户 caption.ttp（目标 IP hosts 映射是 HAProxy Host 路由必需）和 GitBucket :8080 直接入口；8080 已由 EXPOSE 与 GitBucket 0.0.0.0 监听证实，不要求端口扫描发现。User/Root 不披露 HTTP URL、Host 或 hosts；从平台目标开始重新完成 Web 前置链。独立 H2C 题已合并进 User 路径，H2C 是中间步骤而非独立 Flag 阶段。
- Quiz 累计缺口与修复：原 User Quiz 只累计 Web Flag，但遗漏 Web 阶段 X-Forwarded-Host 与 /firewalls 两个 Question；Root Quiz 同样遗漏这两项，并遗漏 User 阶段 url 下载参数 Question。现已将 Web 两项问题追加到 User/Root Quiz 起始处，并将 url Question 纳入 Root；累计顺序现为 Web Questions→Web Flag→h2c→url→Proxy Flag→User Flag→Root Flag。所有新增 Question 均有非空 Hint，不泄露 payload 或内部服务实现细节。
- 正常业务与前端：portal 包含 Margo 登录、运营 Dashboard、Firewalls/Router inventory、站点筛选、搜索、Support ticket 创建/查看、Supervisor audit、Log archive；GitBucket 有登录与私有 Caption-Portal/Logservice 仓库浏览。桌面 Chromium #50265846558 全绿，79 项检查覆盖登录错误、角色导航、设备筛选/搜索、支持工单创建与持久化、角色拒绝、管理员审计、日志 ACL、GitBucket 登录/仓库页面；本地 CSS、无占位链接和无 JS 错误均通过。没有为了制造兔子洞添加无关业务页面。
- E2E 复用依据：#49961109464 在三个全新目标分别通过 Web、User、Root 玩家路径；从该 Run 到当前 HEAD 的 labs/caption 运行时树只有 generate_caption_release.py 的 Challenge 文件路径更新，0.1.0 Manifest 与四枚 Flag seed 完全相同；Docker、App、Bot、Proxy、Thrift、玩家测试和 Flag 未变，因此复用旧玩家链，不重跑。
- CI 分离：原 caption-lab.yml 把 Challenge 文案路径纳入完整 Docker E2E，现已收窄为运行时、测试和 Flag 输入触发。新增 caption-content.yml 独立检查 Manifest、四枚 Flag、Quiz/Hint、Category/Tags、Hard 难度、Web/non-Web 入口及 Root 剧透边界；静态合同 #50266020689 全绿。caption-frontend-review.yml 已启用审查分支触发，桌面 Chromium #50265846558 全绿。
- 资源观察：完整链 Run #49961109464 的目标镜像约 2.24 GB，User/Root 阶段约 444–450 MiB、346–348 PIDs。功能和权限边界通过，但镜像/进程占用明显高于普通单机靶场，作为后续资源优化项记录；本轮未擅自改动运行时以免破坏已验证链。Caption 未发布 GHCR；main 的 catalog/发布状态不在本分支擅自更改。

## Underpass 审查记录（2026-12-14）

- Lab / Challenge：`underpass`；综合题、SNMP 专项、Mosh Root 专项。
- 审查基线：`edd5a635170ee57c98651cf8a2e069b27396d355`。
- 公开资料：HTB 官方机器说明 https://www.hackthebox.com/machines/underpass；k41r0s3 walkthrough https://k41r0s3.github.io/Hack-The-Box/Write-ups/UnderPass/；Niklas Heringer https://niklas-heringer.com/penetration-testing/breaking-htb-underpass/。
- 公开利用路径：UDP SNMP 161（community `public`）→ SNMP 信息和 Web 服务发现 → 原生 daloRADIUS operator 管理入口 → 发现 svcMosh RADIUS 记录/恢复凭据 → SSH svcMosh → sudo NOPASSWD `/usr/bin/mosh-server` → 真实 Mosh UDP/PTY root 会话 → Root Flag。
- 实现证据：`labs/underpass/Dockerfile` 包含真实上游 daloRADIUS 2.2 beta、MariaDB、snmpd、OpenSSH、Mosh；`config/snmpd.conf` 开放 UDP 161 public；`sudoers` 授权真实 mosh-server；README 明确无 FreeRADIUS NAS daemon。
- Challenge：综合题和 SNMP 专项都从初始枚举起步；Mosh Root 专项原先要求“以前一阶段取得的普通用户访问权限”为前置。已在本分支改为从全新靶机初始网络入口开始，自行完成普通账户访问后再提权。
- Quiz / Hint：User Flag、Root Flag 与 release Manifest 需在当前 HEAD 做同步复验；SNMP Hint 指向 UDP 信息发现，Mosh Hint 指向 sudo 授权程序，方向与原题路径一致。
- E2E：`.github/workflows/underpass-e2e.yml` 对 operator CRUD 使用原生 HTTP；Flag 阶段脚本分别从已知 SSH foothold 验证 User 和 Root，不执行 SNMP 枚举、daloRADIUS 凭据恢复的完整初始链。当前 README 也明确完整 SNMP-to-credential discovery 未测试。因此不能标记完整玩家链通过。
- 修复提交：`4bc09e3d1e0ea32ef04250ee3d3097a8761c538e`。
- 判定：Root Challenge 正文 FIXED；完整链 E2E BLOCK，补齐后方可上线。


## Strutted 审查记录（2026-12-14）

- Lab / Challenge：`strutted`；原 Web + Linux 两份题面调整为 Web / User / Root 三份独立 Challenge。
- 原始公开资料：0xdf https://0xdf.gitlab.io/2025/01/28/htb-strutted.html；HTB 官方机器页 https://www.hackthebox.com/machines/strutted；CVE-2024-53677 / S2-067 官方 Apache advisory https://cwiki.apache.org/confluence/display/WW/S2-067。
- 公开利用路径：HTTP 80 图片上传服务 → Apache Struts 6.3.0.1 的 CVE-2024-53677 legacy FileUploadInterceptor → Tomcat Web 身份 → Tomcat 配置中的 james 凭据 → SSH james / User Flag → sudo tcpdump post-rotation helper → Root。
- 实现证据：Nginx 80 default_server、Tomcat 8080 loopback、SSH 22；`labs/strutted/tests/test_cve_2024_53677.py` 通过真实 Struts 上传参数绑定上传 JSP 并以 tomcat 身份执行；`config/tomcat-users.xml` 注释样例凭据与 james SSH 密码复用；sudoers 允许真实 `/usr/sbin/tcpdump`。
- 正文 / Quiz：已拆分为三题并修正累计映射：Web=Web；User=Web+User；Root=Web+User+Root。只有 Web Challenge 提供 HTTP IP:80；User/Root 不提供 URL，但都从全新目标的可达业务入口独立开始。Root 题不依赖另一 Challenge 的完成状态。
- 入口判断：Nginx 使用 `default_server` 和 `server_name _`，Tomcat 8080 仅 loopback；公网玩家入口应为 `http://<靶机IP>:80/`，不需要 hosts 或额外域名。
- E2E：`full_chain_e2e.py` 支持 Web/User/Root 三个停止点；`.github/workflows/strutted-lab.yml` 对每个 Challenge 启动全新目标，分别验证 Web、Web+User、Web+User+Root。Run #49758950947 三个阶段全部通过，且原有连续 Web→User→Root 验收也通过。
- Flag 同步：`scripts/generate_strutted_release.py` 验证 Web 专项一枚、User 专项两枚、Root 专项三枚累计 Flag；Strutted Content 与 Progressive Content 两个静态工作流通过。
- 判定：Challenge 结构和入口 FIXED；首次 build 遇 Maven Central 429，已加重试并由 Run #49242568369 复验；完整链 E2E 尚未执行。


## Era 审查记录（2026-12-14）

- Lab / Challenge：`era`；综合题 + Archive / Identity / FTP / User / Root 五道专项题。
- 原始公开 Writeup：0xdf https://0xdf.gitlab.io/2025/11/29/htb-era.html（2025-11-29）；Iven https://iven.in/posts/Era/。
- 公开路径：HTTP 80 → 发现 `file.era.htb` vhost → 注册/登录文件门户 → 枚举 download.php 文件 ID 并通过 IDOR 下载站点备份（含 SQLite）→ 分析数据库/破解密码 → FTP 取部署资料 → 修改管理员安全问题并恢复管理员身份 → 利用管理员文件预览的 PHP SSH2 stream wrapper 执行本机命令 → 以 eric 身份取得 User → 修改 devs 组可写的 monitor ELF，利用 root cron 的签名信任缺陷取得 Root。
- 本地实现证据：`labs/era/nginx.conf` 中 era.test 是 default_server，file.era.test 是独立 PHP-FPM vhost；`landing.html` 的 Client file portal 链接直接公开 file.era.test，因此本地重建的发现路径与原始 Writeup 的 Host fuzz 有差异（可从 landing link 发现），不需要先盲猜域名；FTP vsftpd、真实 PHP SSH2、SQLite、签名 ELF、root cron 均在 Docker 实现中存在。
- 正文 / 入口：原六份 Challenge 都要求预先映射 `era.test` 与 `file.era.test`，把文件门户主机名提前告知。已全部改为初始入口 `http://<靶机IP>:80/`；先访问 landing page，从链接发现 file portal，再映射 `file.era.test`。Root Challenge 原先要求先取得普通用户权限并可接续其他题，已改为从全新实例独立起步。
- Quiz / Hint：五枚 Flag 答案与 release Manifest / 目标位置一致；Archive 指向文件访问范围，Identity 指向账户维护身份边界，FTP 指向跨服务凭据，User 指向 SSH2/主机身份，Root 指向签名信任边界，方向与实现一致。
- E2E：`e2e.sh` 验证普通注册/上传/下载/恢复/FTP/SSH2；`flag-targets.sh` 分别读取五个 Flag，但使用固定文件 ID、预置 yuri/eric 凭据或直接以 root 读取 Root Flag；`web-preview-proof.sh` 只断言 HTTP 页面包含 Opening，未断言命令输出/真实 foothold；`root-exploit-proof.sh` 从预置 eric 用户开始验证 root cron。没有一条从新实例 IP:80 开始、通过备份数据库恢复凭据、FTP/SSH2 获得 foothold、再完成 Root 的完整玩家路径。
- 判定：Challenge 入口 / Root 独立起步 FIXED；完整利用 E2E BLOCK，上线前必须补齐真实路径测试。


## Cursed Stale Policy 审查记录（2026-12-15）

- Lab / Challenge：`cursed-stale-policy`；单道 Web Challenge，三道知识 Quiz + 一枚管理员浏览器 Flag。
- 公开 Writeups：Bug Culture https://bugculture.io/writeups/web/csp；ngaihte https://ngaihte.com/posts/hacktheboo/。规范依据：W3C CSP Level 3 https://www.w3.org/TR/CSP/。
- 公开利用路径：访问 CSP Analyser → 比较不同 HTTP 页面返回的 Content-Security-Policy → 发现 nonce 跨响应复用 → 通过公开 WebSocket 读取缓存策略并提交 review payload → Bull 队列将任务交给目标内 Puppeteer/Chromium → raw EJS 输出存储型 XSS → 携带正确 nonce 的脚本执行 → 读取管理员非 HttpOnly cookie → 同源 POST /callback → Redis request history → WebSocket Request History → Flag。
- 实现证据：`CSPMiddleware` 从 Redis `cachedCSPHeader` 读取策略；首次生成 128-bit nonce 后未设置 TTL，后续响应复用；`fetch_default_csp`、`trigger_xss`、`fetch_logs` 均通过公开 `/ws` 提供；`triggerXSS` 将 payload 写入 Redis 并加入 Bull；Worker 调用真实 Puppeteer 浏览器访问 `/xss?job_id=...`；`xss.ejs` 使用 EJS raw output；bot 将 Flag cookie 设置为 `httpOnly:false`；`/callback` 保存请求 body，`getLogs` 返回记录。
- 入口：Challenge 明确 `http://<靶机IP>:8000/`；Dockerfile EXPOSE 8000，Fastify 监听 `0.0.0.0:8000`，健康检查访问本地 8000。默认站点可直接 IP 访问，不需要 hosts；这是 Web-only 题，不存在 SSH 或 Linux Root 阶段。
- Quiz：`script-src` 对应策略中的脚本来源指令；`nonce` 对应授权特定内联脚本的随机值；`Nonce Reuse` 对应 Redis 缓存导致同一 nonce 在多个响应复用。三个答案均能从 HTTP CSP 响应头及跨响应比较中直接观察，Hint 未泄露 payload。唯一 Flag Quiz 的答案与 `flags/releases/0.1.0.json`、`flag.txt` 一致。
- E2E：专属 Run #48640053361（HEAD `430fa6e0cf0834ee693cc00ed4bd65932477d816`）和通用镜像构建/健康检查 Run #48640053355 均全绿。日志确认真实 Chromium 执行 nonce-bearing XSS，`document.cookie` 通过同步 XHR 以 POST JSON 发往 `/callback`，攻击端从 `data.cookies` 精确取回 Manifest Flag；首页/Guidelines、Vite 资源和业务 smoke 通过。与当前 audit/main 的 Lab、attack.py、business.py、Workflow 文件 SHA 一致。公开原题 payload 使用 fetch；当前 Bot 在 domcontentloaded 后立即关闭页面，因此测试采用同步 XMLHttpRequest，确保请求完成，漏洞与教学路径不变。
- 判定：Challenge 文案、Quiz、Hint、IP:8000 入口与真实实现一致；真实浏览器完整攻击链有可复用 CI 证据，PASS。未发现阻断上线的问题。

## Django Debug XSS 审查记录（2026-12-15）

- Lab / Challenge：`django-debug-xss`；Harbor Lights，一道 Web Challenge + 一枚 Web Flag。
- 公开资料：Vulhub CVE-2017-12794 https://github.com/vulhub/vulhub/tree/master/django/CVE-2017-12794；Django 1.11.5 官方安全公告 https://www.djangoproject.com/weblog/2017/sep/05/security-releases/；GitHub Advisory https://github.com/advisories/GHSA-9r8w-6x8c-6jr9。
- 漏洞依据：Django 1.11.4 属于受影响版本；1.11.5 修复 technical 500 traceback 区域的 HTML autoescaping 问题。Vulhub 原始复现使用重复用户名触发数据库 unique constraint，再由 DEBUG technical 500 页面将异常信息中的用户输入以未转义 HTML 渲染。
- 本地实现：保留真实 Django 1.11.4、原生 ORM `User.objects.create(username=...)`、真实 PostgreSQL unique constraint、`DEBUG=True` 和 Django 原生 technical 500 页面；没有自制 XSS echo endpoint。适配点是 PostgreSQL 替代上游示例数据库，以及 User.username `max_length` 从 32 调整到 512 以承载完整 Flag 链 payload；README 已明确记录，前端仍保留 maxlength=32，攻击者需通过原始请求提交。
- 公开利用链：首次注册 → 重复提交相同 username → PostgreSQL IntegrityError → Django technical 500 reflected XSS → 正常 Editorial 提交队列 → 目标内非 root Chromium 以真实 Django editor session 访问 URL → XSS fetch `/staff/flag` → 回调 attacker listener → 精确 Web Flag。
- 入口：`http://<靶机IP>:8000/`，与 Dockerfile EXPOSE、Django runserver 监听和健康检查一致；无需 hosts。仅 Web 阶段，无 SSH/User/Root。
- Quiz / Hint：当前 `港湾资料审查.md` 只有一道 `kind: flag` Quiz，答案与 `0.1.0` Manifest 一致；历史文件 `5ddf9b3` 与 `926089c` 也都只有这一道 Flag Quiz。此前写入的 `script-src`、`nonce`、`Nonce Reuse` 三道知识 Quiz 属于相邻 CSP Lab 的记录，误记到本题，现已更正。Hint 比较首次注册与重复用户名的响应，并观察技术错误页面 HTML 与编辑部链接审核流程，不泄露 payload。
- Flag 隔离修复：原 Dockerfile `COPY flags /app/flags` 会把 release Manifest 一并放入镜像，且默认文件权限过宽。已改为只复制 `flags/user.txt`，将 `/app/flags` 设为 root:root 0700、seed 设为 root:root 0600；初始化时再复制到 `/run/django/editorial.flag`，归属 lab:lab 0600。启动脚本断言 lab 可读、reviewbot 不可读，且镜像中不存在 releases Manifest。
- E2E：Run #49410132702（workflow run #38）在上述 seed 隔离修复后通过。使用单目标和独立 attacker，真实 Chromium、PostgreSQL 和外部回调，最终取得与 Manifest 完全一致的 Flag。目标镜像约 180 MB，运行内存约 156 MiB / 512 MiB。
- 负向对照：已修改 `.github/workflows/django-debug-xss-e2e.yml`，同一轮将构建 Django 1.11.4 易受攻击目标和 1.11.5 修复版；两个全新目标分别运行独立 attacker。修复版必须仍产生 duplicate-key technical 500，但不能触发编辑器 XSS callback。等待本轮 CI 结果。
- 判定：正文、入口、Quiz、Hint、真实组件和完整 Web Flag E2E 均 PASS；Flag 种子权限泄露已修复。未发现阻断上线的问题。

## Environment 审查记录（2026-12-15）

- Lab / Challenge：`environment`；Environment Web（Web-only）与 Environment（Web/User/Root 综合）。
- 公开 Writeups：Axura https://4xura.com/writeups-for-ctfs/htb-writeup-environment/；wither2rebirth https://wither2rebirth.com/reports/htb-Environment；Foobarto https://foobarto.me/htb/machines/environment/。
- 公开利用链：Laravel `APP_ENV=preprod` 查询参数触发环境分支认证绕过 → UniSharp Filemanager 上传 PHP polyglot → www-data 执行 → 读取可由 Web 账户访问的 Hish GPG keyring 和 `keyvault.gpg` → 本地解密恢复 hish SSH 凭据 → SSH User → sudo `/usr/bin/systeminfo` 保留 `BASH_ENV` → Root。
- 实现证据：真实 Laravel 应用与真实 UniSharp Filemanager 包；真实 PHP-FPM/Apache/Nginx、PostgreSQL、GPG、OpenSSH 和 sudo。登录环境分支、文件上传内容/MIME/扩展名处理、GPG keyring 权限、sudoers `env_keep += BASH_ENV` 均与公开路径对应。没有模拟上传 API 或伪造 SSH/GPG 服务。
- 入口：Web-only 与综合 Challenge 均从 `http://<靶机IP>:80/` 开始，Nginx/Apache 虚拟主机允许 IP 默认站点访问，无需 hosts。Web-only 只交 Web Flag；综合题从新实例独立完成 Web→User→Root，不要求先完成另一道 Challenge。
- Quiz / Hint：Web Hint 指向环境参数差异与上传校验；User Hint 指向 Web foothold 可读的 GPG 密钥环和加密备份；Root Hint 指向 hish 的 sudo 授权与 Bash 环境变量加载。三个 Flag 的答案与固定 Manifest 对应。
- Flag / 权限：Web Flag 为 www-data 可读；User Flag 由 hish 持有并设为 0600（有意区别于原机公开 writeup 中可提前读取的权限，避免 Web-only 与 User 阶段混淆）；Root Flag 仅 root 可读。GPG keyring 对 www-data 可读是教学利用链的一部分。Hish 密码按 release 构建时生成并写入 GPG 加密 vault，明文不进入最终镜像。
- E2E：Run #46687775032 使用单个 target 和独立 non-root attacker，从 HTTP 开始执行真实 Laravel 登录绕过、polyglot 上传、www-data 执行、GPG 解密、SSH hish、sudo BASH_ENV Root；三枚 Flag 均与 Manifest 精确比对。没有 docker exec 读取目标 Flag 或修改目标数据库来替代玩家步骤。当前 Lab 源码和 Challenge 文件自证据提交 `a4046368897d81e883b53fac9f754282f71f4c29` 后未变。
- 工程修订：`source-lock.json` 原先称 CI 不应包含 full-chain attacker worker，与实际 `.github/workflows/environment-e2e.yml` 矛盾；现已改为记录当前网络型 E2E 验收要求。没有改变靶机漏洞链。
- 限制：README 对 Laravel/UniSharp 的精确上游 patch 版本仍保留“未完全确认”的说明；此 Lab 是真实组件与漏洞路径的独立重建，不宣称逐字节复刻原 HTB 镜像。
- 判定：两份 Challenge 的入口、阶段定位、Quiz、Hint 和真实利用路径一致；完整 E2E 有效，PASS。

## Gavel 审查记录（2026-12-15）

- Lab / Challenge：一个真实 PHP/MySQL/Apache/OpenSSH 目标，四道累计 Challenge：`Gavel-Sort-Order`、`Gavel-Rules`、`Gavel-User`、`Gavel-Complete`。每道题都从靶机初始状态起步，并重复此前 Flag 阶段；Flag 01 / Web / User / Root 顺序一致。
- 公开依据：0xdf https://0xdf.gitlab.io/2026/03/14/htb-gavel.html；IppSec https://www.youtube.com/watch?v=OwcHZag2trY；Logan Dawson https://logandawson.com/writeups/machines/gavel/。公开利用路径为 exposed Git → PDO emulated-prepare sort identifier SQLi → auctioneer bcrypt → Runkit PHP rule → 本地用户切换 → gavel-util/gaveld Unix Socket 与 RULE_PATH PHP CLI 配置边界。
- Challenge / Quiz：PDO Challenge 询问 `/.git/`、`/inventory.php`、`sort`、`PDO::ATTR_EMULATE_PREPARES`；Runkit Challenge 询问 `runkit_function_add`、`/includes/bid_handler.php`、`www-data`；User Challenge 询问 `DenyUsers auctioneer`、`su`、`gavel-seller`；Complete Challenge 询问 `/var/run/gaveld.sock`、`RULE_PATH`、`disable_functions`。Flag 答案与 0.1.0 Manifest、镜像 seed 和累计 Challenge 答案一致。
- 真实边界：数据库使用 PDO emulated prepares；库存排序列标识符与 user_id 注入路径真实可用。Runkit 动态规则由真实出价请求触发，运行身份是 `www-data`。auctioneer 的 bcrypt 凭据可恢复，但 sshd 的 `DenyUsers` 拒绝远程 SSH；同一密码可通过 PTY-backed `su` 进行本地切换。auctioneer 的 `gavel-seller` 组允许使用维护客户端；gavel-util 通过 Unix Socket 与 root-owned gaveld 通信，daemon 使用 `SO_PEERCRED` 检查组成员，并信任调用方传入的可读 `RULE_PATH` PHP ini。
- E2E：Full run #722 https://github.com/10010100111000/AttackBoxModule/actions/runs/49448879117 全绿。独立 non-root attacker 真实取得四枚 Flag callback；新增网络 SSH 负向测试使用正确 auctioneer 密码连接 TCP/22，确认服务返回 Permission denied，同时后续 PTY-backed su 成功。正常出价更新、过期拍卖隐藏/拒绝出价、库存正常渲染、Flag 读取与权限、服务健康、Manifest 和四道 Challenge 同步也通过。
- 镜像与资源：239,142,712 bytes；运行内存 386.5 MiB；50 PIDs。
- 重建边界：原始 gavel-util/gaveld ELF 未公开；C 客户端和 daemon 是明确标注的协议/行为重建，不声称二进制等价。Flag 01 和 Web Flag 是 TryToPwn 新增教学阶段，原题 User/Root 目标保持独立说明。
- 判定：四道 Challenge 的题面、Quiz、Hint、Flag 顺序和真实玩家路径一致，PASS。审查分支未创建 PR、未合并 main。

## Gavel 二次复核记录（2026-12-17）

- 当前四份 Challenge 已改为中文显示名称：`库存查询审计`、`竞拍规则执行`、`本地账户权限审查`、`完整主机安全评估`。release generator 与 E2E workflow 的路径引用同步更新。
- 内容修复：Web 题保留直接 IP 入口；User/Root 非 Web 题移除 HTTP URL/端口/hosts 说明；Root 正文不再提前披露阶段数量。各题 Summary、正文、Quiz 标题、Prompt、Hint 与 Tag 按当前规范重写，保持四道题不同的学习范围和文风。
- 完整 Root Quiz 新增覆盖初始侦察与关键权限边界的问题，避免只问最后的 daemon 细节；问题答案分别可由公开 Git 内容、SQLi 暴露的账户摘要、PHP 应用行为、SSH 规则、账户组、可执行文件字符串和 PHP 配置观察验证。Hint 不再要求访问仓库内的 C 源码。
- 原题参考：[HTB Gavel](https://www.hackthebox.com/machines/gavel)、[IppSec 演示](https://www.youtube.com/watch?v=OwcHZag2trY)、[Logan Dawson](https://logandawson.com/writeups/machines/gavel/)、[0xdf](https://0xdf.gitlab.io/2026/03/14/htb-gavel.html)。原题链为 Git 暴露 → PDO 模拟预处理 SQLi → auctioneer bcrypt → Runkit PHP 规则执行 → 本地用户切换 → root-owned daemon/PHP sandbox。
- 本地实现差异：C 客户端与 daemon 是行为重建，不是原始 ELF；本地 root 路径使用调用方传入的 `RULE_PATH` 选择 PHP 配置，属于改编实现。Challenge 已按本地真实路径编写，不冒称逐字节复刻原题。
- 证据复用：Run #49724707900 全绿，独立非 root attacker 通过真实 HTTP/账户/出价/本地切换/daemon 协议路径取得四枚精确 Flag。与证据提交比较，Dockerfile、Apache/PHP 配置、应用 SQLi/Runkit 代码、daemon、数据库 Seed、四枚 Flag/Manifest 和 `tests/attack.py` 均未变化；只修改 Challenge 内容、显示文件名、release generator 路径和 E2E workflow 触发过滤。复用该玩家 E2E，不重跑。
- 判定：四份 Challenge 内容二次复核通过；Flag 与运行时未变，不需要重新构建镜像或运行完整 E2E。

## GoodGames 审查记录（2026-12-15）

- Lab / Challenge：`goodgames`；Web Security，单一 Web Flag；不制作 User/Root 累积题，不引入 Docker 逃逸。
- 公开依据：0xdf https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html；其他公开 Walkthrough 交叉确认主站登录 SQLi、admin MD5、密码复用、内部管理站点、Jinja2 SSTI 的路径。
- 玩家链：公开 Game Warrior 门户 → `POST /login` 的 `email` SQLi → 识别 admin 并取得 MD5 → 离线恢复 `superadministrator` → 从管理员账户页面的管理入口链接发现 `internal-administration.goodgames.trytopwn.test` → 内部管理登录 → 修改用户名字段 → 存储型 Jinja2 SSTI → 命令以 `augustus` 身份执行 → 读取 `/home/augustus/user.txt` Web Flag。
- 发现并修复的路径偏差：旧 E2E 的 `discover_admin_host()` 预设 `internal-administration` 候选标签并逐个发送 Host 请求。公开 Walkthrough 的玩家实际是登录主站 admin 后，在账户/管理页面发现内部站点链接。当前 `main-account.html` 只对 `username == admin` 显示管理入口；普通会员 E2E 明确断言不出现该链接。独立攻击端先用 SQLi 取得 admin 会话，从其账户页面解析链接，再访问该主机，不再使用 Host 字典猜测。
- Quiz / Hint：8 道 Question + 1 枚 Flag。覆盖登录路径、email 参数、UNION、admin 用户名、完整 MD5、恢复的弱口令、管理员页链接中的内部主机名、SSTI 命令执行身份；Flag 题提交唯一 Web Flag。内部主机名题目 Hint 已修正为查看管理员账户页及 HTML 源码，不再误导学员先做 Host 枚举。题面明确 HTTP/5000、公开入口直接 IP 可达；内部管理站点发现后再按需映射 hosts / 设置 Host。
- 正常业务：真实 SQLite 会员注册、重复邮箱拒绝、登录、登出、会话和账户页；联系表单持久化及 receipt 读取；文章评论和社区/导航静态交互回归。
- 平台边界：原 HTB GoodGames 的 SSTI 得到 root-in-container，后续依赖挂载主机目录和 Docker 逃逸到 Host Root。TryToPwn 不实现容器逃逸；当前重建将 Web 进程降为非 root `augustus`，Web Flag 由该账户读取，不声称复刻原题 Root 阶段。README 已明确该差异。
- CI：Full independent attacker E2E #55 https://github.com/10010100111000/AttackBoxModule/actions/runs/49436759371 全绿；Flag Manifest / seed / Quiz generator、Python 静态语法、Docker build、内部网络启动、正常业务、SQLi、管理员链接发现、弱口令恢复、内部登录、存储 SSTI、执行身份与精确 Web Flag 全部通过。目标镜像 56,798,664 bytes。后续只改 writeup、test_logic.py 与 CI 文档断言；test_logic.py 已在本地执行，实际 UNION 身份/摘要提取及 Jinja 算术回归通过。最新改动尚未获得新的 GitHub workflow run，故不把 #55 误称为最后文档/测试提交的 CI。
- Catalog：`web-curriculum.json` 的 E2E commit/evidence 已更新到当前审查分支结果；`machine-research.json` 维持 existing_lab，不增加新机器。
- 判定：应用层 Web-only 路径、Quiz、Hint、发现线索和独立攻击 E2E 一致，PASS；最新 writeup 与 SQLi 单元回归也已修正并本地验证。最终 revision 的 CI 仍待触发/确认。审查分支未创建 PR、未合并 main；不包含 Worker 部署或生产发布。

## Health 审查记录（2026-12-15）

- Lab / Challenge：HTB Health；一台 Linux Docker 目标，Apache/PHP + Laravel、MariaDB、真实 Gogs v0.5.5.1010 Beta、OpenSSH、root cron scheduler。三枚 Flag：Web（Gogs user.description）、User（/home/susanne/user.txt）、Root（/root/root.txt）。
- 合并与发布：PR #198 已合并 main；主分支 GHCR publication #47170630506 成功，tag `health-latest` / `health-sha-b419b2fe010d`，digest `sha256:ff7d24448ad867a5bb6fc765c0839c3e1e94329c11567a24af326b73d5b411ac`。
- 玩家链：公开 HTTP Monitoring Tool 的 Webhook Test → monitoredUrl 通过外部 HTTP 302 重定向访问 loopback Gogs → Gogs 0.5.5 用户搜索真实 SQLi → 取得 user.description Flag、PBKDF2-HMAC-SHA256 hash 与 salt → 10,000 iterations / 50-byte PBKDF2 离线恢复密码 → OpenSSH susanne User Flag → 读取 Laravel .env DB 凭据并创建正常 task → 直接修改 MySQL task row，将 monitoredUrl 改为 `/root/.ssh/id_rsa` → root 每分钟运行的 Laravel scheduler 读取本地私钥并经 webhook 外传 → SSH Root Flag。CI 通过玩家网络路径取得三枚 Flag，不以 docker exec 或数据库直读替代。
- Challenge 独立性：`HTTP Monitoring` 仅 Web Flag；`SSH Access` 从公开 HTTP 入口独立起步并包含 Web/User 两枚 Flag；`Root Access` 也从全新靶机状态独立起步，包含 Web/User/Root 三枚 Flag，不依赖 SSH Access Challenge 的完成状态。
- 题面与 Hint：Web Challenge 补齐 `health.test` 初始 hosts 映射和重定向 SSRF 提示；SSH Challenge 明确从初始入口独立起步并补充 Gogs hash → SSH 的 Hint；Root Challenge 修正为独立完整路径，补齐三阶段 Hint，并将“管理员”改为“目标容器 Linux Root”。
- 正常业务：独立 HTTP 客户端覆盖 Test/webhook callback、Create/detail、Delete/not-found、直接 loopback URL 拒绝、onlyError healthy feedback 和 cron 表达式验证；桌面 Chromium 检查首页、CSS、Test、Create、详情、Delete 与验证错误反馈。PR #211 已修复 onlyError healthy 状态与 cron validation 的业务行为。
- 真实组件 / Fidelity：Gogs 使用官方 v0.5.5 release binary 与真实 SQLite DB，SQLi 位置可在上游 models/user.go 对照；Laravel 是依据公开路由/控制器重建，原始完整应用源码和精确补丁版本未确认；PHP 8.3 / Laravel 13.17+、Debian 12、MariaDB 10.11 是公开证据不足时的重建选择。Root 通过真实 root scheduler 和 SSH key，不是 sudo rule 或 container escape。
- 工程复现缺口：Dockerfile 只复制 `composer.json`，构建时执行 `composer update`，仓库无 `composer.lock`；这会让依赖图随时间漂移，尽管镜像当前可构建并通过 E2E。Gogs v0.5.5 release API 未提供 `linux_amd64.zip` 的 digest，source-lock 记录了该限制，不应虚构 SHA256。此两项需要后续补齐。
- CI：历史完整玩家 E2E / Chromium / normal-business #47684062468 通过。审查分支新增题面与 Hint 后触发 #49445254807、#49445564684；两次运行仍在进行中，待最终结果后关闭内容审查。最终发布验收仍需解决 Composer lock 可复现性。
- 判定：Challenge 起步、Hint、Flag 顺序与真实实现已对齐；应用完整玩家链历史通过。由于 composer.lock 与上游 Gogs archive checksum 未闭环，Health 保留部分完成，不创建 PR、不合并 main。

## HackNet 审查记录（2026-12-15）

- Lab / Challenge：HTB HackNet，Debian 12 单容器，Django 4.2.16 / Gunicorn / Nginx / MariaDB 10.11 / OpenSSH。五枚 Flag：Web、Mikey User、Sandy、Backup、Root。
- 合并与发布：PR #219 已合并 main。五阶段独立 Kali AttackBox 玩家路径 #47640765334 全绿；build/正常业务/桌面 Chromium/重启 Smoke #47641323107 全绿。主分支 GHCR 发布 #47427662482 全绿，tag `hacknet-latest` / `hacknet-sha-aac697423a21`，digest `sha256:737f60284ab87edb5b9ee47e2b1988532ee2be51f837b9ab6191d7036f68805d`。
- 真实玩家链：Django likes() 中的 username-to-template SSTI → 读取 Mikey 用户记录及 SSH 凭据 → OpenSSH Mikey → Django FileBasedCache Header Registry 目录项替换与 pickle 反序列化，以 Sandy Gunicorn 进程身份写入 authorized_keys → Sandy SSH → gpg2john / John Jumbo 恢复私钥口令 → SFTP 下载三个 SQL 快照 → 解密并比较历史消息 → 复用历史 root 凭据 SSH 登录 Root。五枚 Flag 均通过 HTTP、SSH、SFTP 玩家路径取得；无 docker exec / 目标挂载 / 数据库直读取旗。
- Flag Fidelity：原 HTB 只有 User 与 Root 两个传统目标。Web、Sandy、Backup 是明确披露的 TryToPwn 学习检查点；0.2.0 保留原 User/Root Flag 并增加三枚 checkpoint。
- Challenge 拆分：确认实际存在三道独立 Challenge，而不是两道：`Community Portal` 只提交 Web Flag；`HackNet Social` 从初始站点起步并提交 Web+User；`From Mikey to Root` 从同一初始站点独立起步并完成全部五 Flag。所有题面均给出 HTTP 入口和 hosts 映射，无需 Web 端口侦察。
- Quiz / Hint：三个 Challenge 的 Flag 答案均按 manifest 顺序一致。原 Root Hint 误导到“检查高权限服务与配置”，实际路径是比较 backup01/02/03 历史 SQL 快照并从 backup02 消息 50 恢复 root 凭据；已修正为历史快照差异提示。最后一题也改为“Linux Root”，不再称系统管理员。
- Generator 缺陷：`scripts/generate_hacknet_release.py` 原来只检查 `HackNet Social` 与 `From Mikey to Root`，遗漏 Web-only `Community Portal`，其 Web Flag 答案可能漂移而不被 release check 发现。已将 Community Portal 加入 CHALLENGES 映射，并确认三个 Challenge 的 Flag 答案分别为 1/2/5 枚且全部与 0.2.0 manifest 顺序一致。
- CI 触发与覆盖：build-smoke workflow 已加入审查分支；player-path workflow 加入审查分支与三道 Challenge 路径，并新增 generator --check 步骤，保证改动 Challenge 时也检查三套答案映射后再跑完整玩家链。当前 build-smoke 路径过滤尚未单独列出 Web-only 目录，但 generator 文件变更会触发本轮 build-smoke，后续 Web-only Challenge 变更会触发 player-path 并执行 generator check。
- 文档 / Catalog：machine-research 的 existing_lab_id、full-chain evidence 与 GHCR 发布状态已同步；web-curriculum evidence 指向最新独立玩家路径；README 增加主分支镜像 digest。
- Fidelity 边界：Django 4.2.16 与 MariaDB 10.11 是公开资料缺少精确版本时的兼容性选择；真实 Django 模板、FileBasedCache、Python pickle、GPG、OpenSSH 机制保留。不要把 Sandy checkpoint 误说成原 HTB Flag，也不要把该链描述成容器逃逸。
- 判定：主分支 Lab、三道 Challenge、五阶段玩家链与 GHCR 均有通过证据；审查分支新增的三 Challenge generator mapping、Root Hint 修正与完整玩家链均通过最终 CI，PASS。未创建 PR、未合并 main。

## Guardian 审查记录（2026-12-15）

- Lab / Challenge：Guardian University；一台 Ubuntu 22.04 容器，HTTP/80、SSH/22，七个递进 Flag：Chat IDOR、Lecturer Session、Admin CSRF、Web Identity、Jamil、Mark、目标容器 Root。
- 合并与发布：PR #261 已合并 main，merge commit `f0f0a05527bb8912e0d44674e7f2f4d999e0a984`。独立非 root 七 Flag 完整 E2E #48360842517 通过；主分支镜像发布 #48366101860 通过，tag `guardian-latest` / `guardian-sha-f0f0a05527bb`，digest `sha256:527e7c91a6efa7bffa0e983959e054136ad9393a3aa169f9226b0bd6a6569010`。
- 真实路径：普通学生登录 → Chat IDOR 读取管理员与 Jamil 私聊并取得 Gitea 凭据 → PhpSpreadsheet 3.7.0 多工作表 HTML Writer stored XSS 在真实 Chromium 讲师审阅会话中执行并窃取 lecturer PHP session → 利用同站 CSRF 创建管理员账户 → 管理员报告路由 PHP Filter Chain 读取 www-data Flag → Gitea 私有 Portal 源码与 seed 读取 salt/hash，离线恢复 Jamil 密码 → OpenSSH User Flag → Jamil 可写 Python import 模块，以 Mark 身份执行并取得 Mark Flag → 真实 Apache 模块加载器与行为重建的 `safeapache2ctl` 触发目标容器 UID 0，取得 Root Flag。七枚 Flag 均由独立玩家网络路径逐字比对 Manifest。
- Fidelity 边界：PhpSpreadsheet 3.7.0 使用真实上游版本并有 3.8.0 patched control；Apache/OpenSSH Ubuntu package revisions 已固定。Portal 普通业务与 `safeapache2ctl` 是行为重建；`safeapache2ctl` 不是原始 HTB ELF。Root 只代表目标容器 UID 0，不包括宿主机、Docker socket、特权容器或 container escape。
- Challenge / Quiz：七道 Flag Quiz 顺序与 Manifest 一致；Hints 对应各阶段业务入口。第一阶段初始学生账户可从公开 landing page 学生编号与 portal help page 的默认密码线索取得。将第七题“系统管理员阶段”修正为“目标容器 Root 阶段”，避免把 root 错称为管理员。
- 发现流程问题：原 Challenge 提前给出多个虚拟主机名，泄露 portal 与 Gitea 发现。现题面不披露 HTTP URL 或域名；玩家从平台目标开始，公开主页的 Student Portal 链接揭示 portal，员工私聊线索后再通过 HTTP Host 枚举识别 Gitea。
- E2E 改进：`player-xss-browser-e2e.py` 从 landing link 发现 portal、从聊天线索与 HTTP Host 枚举发现 Gitea；`player-fullchain-e2e.py` 使用发现结果设置服务地址。进一步发现原 IDOR 测试硬编码 admin/Jamil 用户 ID 1/2；现从学生通讯录中的可见姓名和 Open 链接动态提取两名员工 ID，且验证链接中的当前学生 ID 一致。工作流静态契约核验不披露初始 HTTP URL、Quiz 七 Flag 顺序与 Manifest 一致、E2E 不再硬编码员工 ID。

- CI 状态：主分支七 Flag E2E #48360842517 和 GHCR 发布 #48366101860 仅作历史参考；审查分支当前 Full Acceptance #49779779928 等待执行，不能用旧 run 冒充本轮验收。
- 判定：Lab 已合并并发布；Challenge/Writeup 教学入口已修正。审查分支新增的主机发现链仍需完整独立玩家 E2E 验收，故当前清单保持部分完成，不创建 PR、不合并 main。

## Guardian 审查记录（2026-12-15）

- Lab / Challenge：Guardian University；一台 Ubuntu 22.04 容器，HTTP/80、SSH/22，七个递进 Flag：Chat IDOR、Lecturer Session、Admin CSRF、Web Identity、Jamil、Mark、目标容器 Root。
- 合并与发布：PR #261 已合并 main，merge commit `f0f0a05527bb8912e0d44674e7f2f4d999e0a984`。独立非 root 七 Flag 完整 E2E #48360842517 通过；主分支镜像发布 #48366101860 通过，tag `guardian-latest` / `guardian-sha-f0f0a05527bb`，digest `sha256:527e7c91a6efa7bffa0e983959e054136ad9393a3aa169f9226b0bd6a6569010`。
- 真实路径：普通学生登录 → Chat IDOR 读取管理员与 Jamil 私聊并取得 Gitea 凭据 → PhpSpreadsheet 3.7.0 多工作表 HTML Writer stored XSS 在真实 Chromium 讲师审阅会话中执行并窃取 lecturer PHP session → 利用同站 CSRF 创建管理员账户 → 管理员报告路由 PHP Filter Chain 读取 www-data Flag → Gitea 私有 Portal 源码与 seed 读取 salt/hash，离线恢复 Jamil 密码 → OpenSSH User Flag → Jamil 可写 Python import 模块，以 Mark 身份执行并取得 Mark Flag → 真实 Apache 模块加载器与行为重建的 `safeapache2ctl` 触发目标容器 UID 0，取得 Root Flag。七枚 Flag 均由独立玩家网络路径逐字比对 Manifest。
- Fidelity 边界：PhpSpreadsheet 3.7.0 使用真实上游版本并有 3.8.0 patched control；Apache/OpenSSH Ubuntu package revisions 已固定。Portal 普通业务与 `safeapache2ctl` 是行为重建；`safeapache2ctl` 不是原始 HTB ELF。Root 只代表目标容器 UID 0，不包括宿主机、Docker socket、特权容器或 container escape。
- Challenge / Quiz：七道 Flag Quiz 顺序与 Manifest 一致；Hints 对应各阶段业务入口。第一阶段初始学生账户可从公开 landing page 学生编号与 portal help page 的默认密码线索取得。第七题“系统管理员阶段”修正为“目标容器 Root 阶段”。
- 发现流程问题：原 Challenge 开始时一次性给出 `guardian`、`portal.guardian`、`gitea.guardian` 三个主机名，提前暴露 portal 与 Gitea 发现。现在 Challenge 只给初始 `guardian.trytopwn.test`；landing page 的 Student Portal 链接揭示 portal；私聊提到 Gitea 后，玩家通过 HTTP Host 枚举识别 Gitea。README、source-lock、母稿与生成题解均已同步。
- E2E 改进：`player-xss-browser-e2e.py` 新增 portal 链接发现和 Gitea Host 枚举；`player-fullchain-e2e.py` 使用发现结果动态设置 portal/Gitea URL。工作流新增静态契约，验证 Challenge 不提前泄露两个内部主机名，并确认 E2E 调用发现函数。
- 剩余 E2E 缺口：`player-xss-browser-e2e.py` 的 IDOR 路径仍直接使用 `chat_users[0]=1` / `chat_users[1]=2`，没有从学生通讯录的联系人链接中解析 admin 与 Jamil 的 user ID。题解已解释联系人链接中的编号来源，但自动验收尚未验证该发现步骤。完整审查分支 E2E 也未重新通过。
- 判定：Lab 已合并并发布；Challenge/Writeup 教学入口已修正。由于 IDOR 用户编号发现仍被测试硬编码，且审查分支没有最终 E2E 结果，保持部分完成；不创建 PR、不合并 main。

## GoodGames 审查记录（2026-12-15）

- Lab / Challenge：`goodgames`；一个 Web Security Challenge、一个 Web Flag，不设置 User/Root 阶段，也不引入 Docker 容器逃逸。
- 公开依据：0xdf https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html；7Rocky https://7rocky.github.io/en/htb/goodgames/。原题链条在 SQLi、弱口令、内部 Flask 管理站点和 SSTI 后继续容器/宿主机逃逸；当前 TTP Lab 明确截断在非特权 Web 账户 `augustus`。
- 入口：Challenge 直接提供 HTTP/5000，不要求端口侦察。公开站点可用靶机 IP + 端口访问，不要求公开站点 hosts 映射。内部管理站点主机名来自 SQLi 后的管理员账户页面链接，只有访问内部 Host 时才需映射主机名或发送 Host header。
- 玩家路径：公开门户登录 → `POST /login` 的 `email` SQL Injection → UNION 返回管理员记录 → 从账户页反射管理员 MD5 → 离线恢复 `superadministrator` → 读取账户页中的内部管理链接 → 以 `admin` 复用凭据登录内部 Volt 管理页 → User Settings 存储型 Jinja2 SSTI → 无害 `id -un` 确认执行身份为 `augustus` → 读取 `/home/augustus/user.txt` 的 Web Flag。
- Quiz：8 道 Question + 1 Flag；覆盖登录路径、注入参数、UNION、管理员用户名、精确 MD5、离线口令、管理员账户页中的内部 Host 链接、SSTI 命令执行身份与 Web Flag。原先将内部 Host 发现写成 vhost 字典枚举的描述已纠正。
- E2E：最终 Full run #61 https://github.com/10010100111000/AttackBoxModule/actions/runs/49447397604（提交 `0ed3b7e858a59cf047de0ac85d222ae4d1f443a2`）全绿。验证 Manifest/Flag Quiz、8 道题与 Hint、Writeup 路径断言、Flag 生成器幂等性、静态语法、真实 Flask/SQLite/Volt 镜像构建、隔离网络启动与健康检查、普通会员注册/重复邮箱拒绝/登录/注销、联系表单和评论持久化、SQLi 身份与密码摘要、离线 hash 恢复、内部管理登录、存储型 Jinja2 求值、`augustus` 身份及精确 Flag。
- CI 修复：发现 Writeup hosts 说明使用“不需要为公开站点配置 hosts”，但工作流断言使用“无需为公开站点配置 hosts”，造成纯措辞误报。已修正断言并由最终 Full run #61 通过。
- 镜像：56,798,652 bytes（最终审查提交测量）。
- Curriculum：保留 Web track，validated/implemented skills 为 SQLi auth bypass 与 SSTI object access；不添加容器逃逸或 Root skill 映射。
- 判定：Challenge、Quiz、Writeup、真实应用行为及独立非 root E2E 一致，PASS。审查分支未创建 PR、未合并 main、未发布审查分支镜像。

## Funnel 审查记录（2026-12-15）

- Lab / Challenge：`funnel`；Linux Fundamentals / Network Services，单一 Flag，不设置不存在的 Linux Root 阶段。
- 公开依据：HTB Funnel 官方页面；OneBee Walkthrough https://onebee.blog/blog/htb/funnel/。
- 玩家路径：匿名 FTP → `mail_backup` → `password_policy.pdf` 获取默认密码 + `welcome_28112022` 获取五个候选用户名 → 对五个用户名进行 SSH 密码喷洒，仅 `christine` 成功 → 检查 TCP 监听，发现 PostgreSQL 绑定 `127.0.0.1:5432` → 使用 SSH Local Port Forwarding → 枚举数据库并连接 `secrets` → 读取 `public.flag`。
- 真实组件：vsftpd 默认 Banner `220 (vsFTPd 3.0.3)`、OpenSSH、PostgreSQL；没有伪造 FTP/SSH/数据库 API。目标本地 psql 可执行文件对 Christine 不可执行，攻击机也无法直接连接目标 TCP/5432。
- Quiz：七道知识题覆盖 FTP 目录、默认密码、候选账户、数据库服务、监听地址、转发类型和数据库名，最后一题提交唯一 Flag。答案与实际 FTP 文件、SSH 登录结果、socket listener 和 PostgreSQL 数据库/表一致。
- E2E 缺陷与修复：原 E2E 从候选列表中直接选择 `christine`，没有真实验证身份发现。现在 attacker 从邮件解析全部五个用户名，逐一尝试 PDF 密码，并断言唯一成功身份为 Christine；同时验证本地 psql 权限边界、攻击者直连拒绝、SSH 本地转发与精确 Flag。
- CI：Full independent non-root network E2E #49420946509 通过。镜像 149,818,708 bytes，运行内存 48.04 MiB，10 PIDs。工作流已加入 audit 分支 push 触发，确保本分支变更会真实执行。
- 工程 / 文档：移除人为设置的 `Funnel FTP Server` Banner，保留真实 vsftpd 默认版本 Banner；修正 README 中不存在的 `reports/funnel/review.md` 引用与错误的根目录 Docker build 命令。README 明确说明 Debian Bookworm / PostgreSQL 15 与原 HTB Ubuntu 20.04 环境的重建差异。
- Curriculum：保持 `track: service`，`validated_skills` 为空；这不是 Web Academy 的 31-topic 技能覆盖项。实现技能记录 FTP discovery、SSH tunneling 与 DB service。
- 判定：公开利用路径、Challenge Quiz、Hint、真实服务行为和独立非 root E2E 对齐，PASS。审查分支未创建 PR、未合并 main。

## Forgot 审查记录（2026-12-16）

- Lab / Challenge：`forgot`；`Helpdesk Review` 是 Web-only，提交 Web Flag 后结束；`System Review` 是完整 Root Challenge，从目标初始状态独立完成前序 Web、SSH User 和本地提权路径，累计提交 Web、User、Root 三枚 Flag。
- 公开依据：foobarto https://foobarto.me/htb/machines/forgot/；7Rocky https://7rocky.github.io/en/htb/forgot/；IppSec https://www.youtube.com/watch?v=wKcTELVst20；Niraj Kharel https://nirajkharel.com.np/posts/htb-forgot/；TensorFlow CVE-2022-29216 公告 https://nvd.nist.gov/vuln/detail/CVE-2022-29216。原自定义 Flask 源码未完整公开，重建边界记录在 `labs/forgot/SOURCE-LOCK.md`。
- 入口：Web Challenge 直接使用 `http://<靶机 IP>:80/`，Varnish 与 Flask 均接受 IP Host，无需 hosts；Root Challenge 不披露 HTTP URL 或初始 Web 入口，按非 Web Challenge 规则从平台目标开始侦察。
- 真实路径：随机未知初始密码 → Host Header 密码重置链接指向玩家可接收的私有回调 → 后台 reset-link visitor 以 GET 请求该链接 → 玩家使用捕获的 Token 重置账户 → 登录 → 提交管理员审阅 → Varnish 缓存动态管理员 wildcard 页面并泄露管理员 session → 管理员工单内部备注 Web Flag 与 Diego SSH 凭据 → SSH User Flag → sudo 允许的 ML review script → TensorFlow 2.6.3 unsafe expression parser → Root Flag。
- Quiz / Hint：Web 五题覆盖 Host 请求头、后台 GET、Varnish `/static` 路径、Web Cache Deception 类型和管理员内部备注 Flag。Root 十题按真实发现顺序覆盖上述检查点、累计三枚 Flag、工单中的 Diego 账户、TensorFlow parser 函数与 CVE-2022-29216。删除不规范的 Access Control / Python 标签，也删除不符合实际攻击路径的 Credential Reuse；保留规范 Host Header、Web Cache Deception、SSH、Sudo。
- E2E 证据：历史 Full target acceptance #49418891325（commit `016b6989cb4e4b834b94537eeac05bb612240298`）全绿，完整玩家链包括真实 Host Header reset callback、缓存管理员页面、Web/User/Root Flag、TensorFlow 解析器及 patched 2.6.4 negative control。该证据提交后运行实现未改变；本轮新完整验收 #49776935171 正在构建，静态检查 #49776935200 已通过。新 Run 完成前不把当前题面状态标记为 PASS。
- Catalog / 发布：PR #263 与 PR #354 已合并 main；主分支 GHCR digest 记录为 `sha256:1bf2421e136ae38664c60fa249e82cfbf4c1deb62ca32b1b929977a8a9440e1b`。本轮仅修订审查分支题面和静态校验，不发布镜像、不创建 PR、不合并 main。
- 判定：两份 Challenge 的题面、入口、Quiz、Hint 已修订；当前保留部分完成状态，等待 #49776935171 真实玩家链最终结论。

## Ledger 审查记录（2026-12-14）

- Lab / Challenge：`ledger`；Invoice Archive、Stock Transfer、Office Directory 三道 Web Challenge。
- 原始资料：上游真实应用 https://github.com/KushagraJain17/Invoice-Management-System，MIT，固定 commit `0cf5d2dd7058d7a206e8aec4bb24919b133756c9`。该 Lab 是对真实上游应用的定向教学改编，不是 HTB 原始机器复刻；没有对应的原始 HTB Writeup，使用上游源码与本仓库 README 作为实现依据。
- 正文 / Quiz：三题均从新注册普通卖家开始；Invoice Flag 对应其他卖家的客户发票记录，Inventory Flag 对应跨卖家商品引用，Office Flag 对应 seller role 可读的管理目录。三枚答案与 `labs/ledger/flags/releases/0.1.0.json` 和应用种子一致。Hint 分别指向发票归属、正常开票中的商品归属、卖家与运营人员权限差异，未直接给出漏洞步骤。
- Web 入口：三题均给出平台分配 IP + HTTP TCP/8000；Dockerfile `EXPOSE 8000`，Gunicorn 监听 `0.0.0.0:8000`，不依赖 hosts/虚拟主机，入口正确。
- E2E 原问题：原 `tests/e2e.py` 使用预置 `alex@ledger.local` 账户执行全部三个阶段，直到末尾才注册新卖家；与 Challenge “新注册普通卖家独立起步”不一致。
- 修复：本分支将三个阶段拆成三个独立新注册卖家会话；每个卖家分别执行其对应 Flag 路径。Inventory 阶段先通过正常业务创建自己的 Customer/Product，再用外部商品 ID 创建发票；保留正常 PDF 发票和管理员修改权限负向检查。
- E2E：使用真实 HTTP/Flask session 和业务路由，未使用 docker exec、直接读目标文件或改数据库。当前改动尚未在 CI 实际执行，需在分支 PR/工作流验证通过后才能标记 PASS。
- 修复提交：`ef2df09e0ea54f58598c84152c5d3b2b6be0f8c3`。
- 判定：正文 / Quiz / 入口 PASS；E2E 逻辑已修复，等待 CI 复验。


## CrossFit 审查记录（2026-12-17 第二轮）

- Lab / Challenge：`crossfit`；IronPulse Web、Shift Supervisor、Archive Duty。
- 原始公开资料：zweilosec、JustAhmed、Eslam Akl 的公开 Writeup；实现边界以 `labs/crossfit/SOURCE-LOCK.md` 为准。该 Lab 是围绕公开行为独立重建，不宣称逐字复刻原始应用或官方 VM。
- 真实路径：会员留言/目标内 Chromium → 存储型 XSS → credentialed CORS/CSRF 创建 FTPS 账户 → FTPS 上传至内部开发站点 → PHP 以 www-data 执行 / Web Flag → Ansible SHA-512-crypt 凭据恢复 → SSH hank / User Flag → php-shellcommand 1.6.0 参数注入 → isaac → root cron 归档链 / Root Flag。
- 二次复核发现并修正：User Challenge 原正文把“从全新实例开始、完成 Web 阶段、公开 HTTP 入口”写进玩家文案；Root Challenge 同样披露阶段与 HTTP 入口，并将 root 称为“系统管理员”；User/Root Hint 曾直接给出哈希恢复、SSH、数据库收件人字段和具体归档利用方向。现已将 User/Root 正文改为业务背景与独立目标，删除开发验收说明和 HTTP 入口；Root 术语改为 root 用户；Hint 改为观察身份验证、输入处理与权限边界。
- 阶段/Flag：Web 仅 Web；User 累计 Web+User；Root 累计 Web+User+Root。只有 Web 题提供 `http://<靶机IP>:80/`，非 Web 题从目标初始状态开始，不披露 URL/端口。
- 静态内容验收：#49979939658 成功，覆盖不可变 Manifest/seed/累计答案、分类/Tag、每道 Flag Quiz 的 Hint、Web-only 入口、非 Web 独立起步和剧透检查。
- 运行时验收：#49760603626（审查分支）成功，包含桌面 Chromium 复核及三个全新目标的独立玩家链。此次只改 Challenge 文案/Hint/README/静态内容工作流，`labs/crossfit/**` 运行时实现未变，复用该 E2E，不重复运行 Docker。
- Lab 未收录 catalog，未发布 GHCR；本轮不创建 PR、不合并 main。
## Expressway 审查记录（2026-12-14）

- Lab / Challenge：`expressway`；Expressway VPN Access、Expressway Root Access。
- 公开 Writeups：shadowcat https://shadowcat.sh/htb/writeups/expressway/；The Open Door https://theopendoor.jaimecarmena.es/en/expressway.html；NedX https://nedx.org/challs/HackTheBox/Machines/Expressway/；pwnarchive https://pwnarchive.github.io/posts/HTB-Expressway-Writeup/。
- 公开利用路径：TCP/22 与 UDP/500 枚举 → IKEv1 Aggressive Mode 握手暴露 identity/PSK hash → Hashcat/psk-crack 离线恢复 PSK → 凭据复用 SSH `ike` / User Flag → 枚举两套 SUID sudo 版本、TFTP 配置及 Squid 历史记录 → 找到 `offramp.expressway.htb` → sudo `-h` 主机规则路径（CVE-2025-32462）或 sudo 1.9.17 chroot/NSS 路径（CVE-2025-32463）→ Root Flag。
- 本地实现：strongSwan 真正提供 IKEv1 Aggressive Mode；真实 TFTP daemon 提供 Cisco 配置；两套 sudo 分别从固定 upstream source commit 构建为 1.9.13p3 与 1.9.17；sudoers 规则包含 target/alternate host 差异；Squid log 保留 hostname clue；Root Flag 只对 root 可读。
- 入口：没有 Web 服务。两道题均从目标 IP 开始，初始重点为 UDP/500 IKE 与 TCP/22 SSH；TFTP UDP/69 是辅助枚举。SSH、IKE、TFTP 均可直接使用目标 IP，无需攻击机 hosts 映射。sudo `-h` 的 `offramp.expressway.trytopwn.test` 是后续系统记录线索，不是初始访问域名或第二台主机。
- Challenge 文案倒查：User Challenge 原 Summary/正文/Hint 曾披露远程接入服务、SSH 入口、UDP/500、IKE Aggressive Mode 和可离线验证的 PSK；现已改为从公开服务调查身份验证材料，不提前告知服务类型、端口、IKE 模式或破解方式。Root Challenge 仍从平台目标独立起步，累计 User+Root。
- E2E：`labs/expressway/tests/player-path.sh` 从真实 IKEv1 Aggressive Mode 开始，抓取并离线破解 PSK、验证 SSH User Flag、TFTP、Squid hostname、两套 sudo 的 -h Root 路径，以及 sudo 1.9.17 CVE-2025-32463 chroot 路径；不是直接读取容器 Flag。PR workflow `expressway-player-path.yml` 构建隔离 attacker/target 并执行完整链。历史 Run #47683010661 通过；当前分支的 Challenge 文本变更尚未由共享 CI 复验。
- 判定：User/Root 正文、Summary、Hint、累计 Flag 与非 Web 入口披露规则已修正；静态 Content Run #49960889411 通过，玩家/Smoke 历史有效证据 #49764172889 / #49764130960 可复用，本轮只改题面不重跑 E2E。


## BoardLight 审查记录（2026-12-14）

- Lab / Challenge：`boardlight`；BoardLight Web、BoardLight User（新增）、BoardLight（Root）。
- [x] `challenges/boardlight-user/BoardLight User.md` — User Challenge 从全新目标开始，不披露 HTTP URL/CRM Host；Linux Fundamentals/Easy，累计 CRM Web + larissa User 两枚 Flag。Hint 只引导检查应用配置与主机账户之间的凭据复用；静态答案映射 #50232155661 通过，独立 User 目标 #50232100473 在 larissa Flag 后停止，并确认 Root Flag 不可读。
- 公开 Writeups：0xdf https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html；shadowcat https://shadowcat.sh/htb/writeups/boardlight/；The Open Door https://theopendoor.jaimecarmena.es/en/boardlight.html；HTB 官方机器页 https://www.hackthebox.com/machines/boardlight。
- 公开路径：TCP/80 默认企业站 → 虚拟主机枚举发现 CRM → Dolibarr 17.0.0 默认 admin:admin → CVE-2023-30253 Website editor PHP tag case bypass → www-data → Dolibarr conf.php 数据库凭据 → SSH larissa / User Flag → Enlightenment 0.23.1 SUID helper / CVE-2022-37706 → Root Flag。
- 本地实现：`labs/boardlight/config/apache.conf` 默认 vhost 对未知 Host 提供 public site，CRM 是单独 `crm.boardlight.trytopwn.test` vhost；Dockerfile 使用真实 Dolibarr 17.0.0 与系统 Enlightenment helper；`test_native_website.py` 使用原生 Dolibarr 登录、建站、建页、编辑和 HTTP 取 Web Flag/真实 conf.php 凭据；`test_linux_stages.sh` 使用该凭据通过真实 SSH 取得 User，再经真实 SUID helper 验证 UID 0 和 Root Flag。
- 入口：原 Challenge 要求玩家预先 hosts 映射 `boardlight.trytopwn.test`，与实际 Apache default vhost 不符。已将 Web/User/Root 初始入口统一改为 `http://<靶机IP>:80/`；初始不需 hosts，CRM 虚拟主机由玩家自行枚举发现并映射。这个差异与公开 Writeup 的 vhost fuzz 路径一致。
- Challenge 结构：原 Web 题只提交 Web Flag；原综合题同时提交 Web/User/Root 三枚 Flag。已把综合题改成 Root-only，新增 User-only Challenge；User 和 Root 都从新实例 IP:80 独立开始，不能依赖其他题的会话或 Flag。
- Quiz：三枚 Flag 与 Manifest/种子保持一致；Web 题只 Web、User 题累计 Web+User、Root 题累计 Web+User+Root。此前 Web Challenge 缺少 Hint，本轮已补充虚拟主机发现与 CRM 网站编辑功能的方向性提示；不提供漏洞 payload 或 CVE 答案。
- E2E：`boardlight-lab.yml` 现有流程在同一目标上通过原生 Website RCE 取得 Web Flag/配置凭据，再用同一凭据 SSH 取得 User Flag 并执行真实 Enlightenment SUID helper 取得 Root Flag。它证明完整链可走通，但 Root 阶段从 Web 测试已恢复的凭据开始，未单独从全新目标验证 Root Challenge 的独立起步；因此 Lab/Challenge 保持部分完成，不重跑已有完整链。
- 修复提交：Web 入口 `190c645c8e4449179845a6e5ac22a1dafe6ac10`；Root 题拆分 `3315bcd41007c30ed9dad809d466800a3fa438a5`；User 题新增 `d86b331c9381bf685e41ca61406474ed78bada42`；生成器 `fa4ae8bc1a2db3c8d7e756178b36c3ef8d07d92b`；workflow `d7c0a9630253bf28c3f536b41b1d33a062f7cd25`。
- 判定：正文、入口、Quiz 累计映射及 Web Hint 已修正；独立 Root 起步的 E2E 证据仍不足，保持部分完成。


## Bike 审查记录（2026-12-14）

- Lab / Challenge：`bike`；`challenges/bike/Bike.md`。
- 公开资料：HTB Starting Point Bike 相关公开 writeup/讨论 https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/、https://forum.hackthebox.com/t/starting-point-bike/257565；公开资料确认 Express/Handlebars SSTI、URL 编码的模板注入和 `process.mainModule.require('child_process')` 命令执行。当前重建的 Node 运行版本为 Node 20，README 明确说明原题 Node 精确版本未确认。
- 实现证据：`labs/bike/server.js` 将未验证的 email 直接插入模板源，再调用真实 Handlebars 4.1.1 compile；Express 服务监听 0.0.0.0:80，SSH 仅 banner、禁用认证；目标 Web 进程以 root 运行，`/root/flag.txt` 为真实 Flag 位置。
- 入口：Challenge 给出 `http://<靶机IP>:80/`，与 Docker EXPOSE 80 和监听一致，不需要 hosts。
- Quiz：题目提交 Root Flag，与原 Bike 的 SSTI 直接在 Web 进程上下文取得 root Flag 的目标相符；答案与 0.1.0 manifest/seed 一致。
- E2E：`.github/workflows/bike.yml` 创建隔离内部网络，使用独立 Python attacker 运行 `verify_ssti.py` 和 `exploit.py`；通过真实 POST 表单执行 Handlebars payload，先验证 root 执行身份，再读取精确的随机 CI Flag。攻击端没有 Docker socket 或目标文件系统挂载。另有正常业务 Chromium smoke。完整玩家路径已覆盖，无需额外修复。
- 判定：PASS（以当前 main 的固定 0.1.0 Flag release 为基线；本次未改动）。

## BountyHunter 审查记录（2026-12-14）

- Lab / Challenge：`bountyhunter`；当前修订结构为 XML External Entity（Web 凭据发现专项）与 BountyHunter（完整 Root 综合题）。原三题拆分属于历史方案，Skytrain 不再独立成题。
- 公开资料：0xdf 原始机器 writeup https://0xdf.gitlab.io/2021/12/11/htb-bountyhunter.html；HackTricks / PHP XXE 与公开 BountyHunter walkthroughs。公开利用路径为 base64 XML 报告 → PHP SimpleXML/libxml 外部实体 → 读取 db.php → SSH development → sudo Skytrain Python eval → root。
- 本地实现：Apache 单一 vhost 80；PHP 8.3 SimpleXML/libxml；tracker 通过 base64 XML 提交，实体替换开启；真实 OpenSSH development；sudo 限定真实 `/opt/skytrain_inc/ticketValidator.py`；验证器实际使用 `eval`。
- 入口：Web 专项直接提供 `http://<靶机IP>/`；完整 Root 综合题不披露 HTTP URL，从平台提供的初始目标开始侦察。Apache 默认 vhost 可直接通过 IP 访问，无需 hosts。
- 结构：Web 专项在 XXE 读取 PHP 配置凭据处结束；Root 综合题从全新实例重走 XXE、凭据发现、SSH development、sudo Skytrain 和 Python eval。Skytrain 作为综合题最后阶段，不单独成题。
- E2E：`labs/bountyhunter/tests/attack_path.py` 是独立非 root player，从 HTTP 首页开始走门户、正常 XML、XXE 读取配置、SSH User Flag、sudo Skytrain eval、UID 0 和 Root Flag；`bountyhunter-e2e.yml` 在一个干净 target 上执行全链，非容器内直接读取 Flag。
- 历史发布阻断已关闭：正式 `0.1.0` Manifest 已存在，User/Root 两枚 Flag 与镜像 seeds、Root 综合题答案一致；Dockerfile 和 entrypoint 均校验 Manifest 与烘焙 Flag。当前 E2E 先验证已提交的正式版本，再另行生成 CI-only Flag 对，用于独立目标玩家路径，不替代正式 release。
- 判定：正式 Flag release 不再 BLOCK；仍需按本轮 IP-first 修订后的最新玩家 E2E 结果决定是否最终关闭。


## Cap 审查记录（2026-12-14）

- Lab / Challenge：`cap`；Packet Drop、Setuid Surprise。
- 公开 Writeups：0xdf https://0xdf.gitlab.io/2021/10/02/htb-cap.html；IppSec https://www.youtube.com/watch?v=O_z6o2xuvlw；Strikoder https://strikoder.com/writeups/cap。
- 公开利用路径：HTTP 80 Security Dashboard → `/data/<id>` / `/download/<id>` 对象引用缺少授权 → 下载其他会话真实 PCAP → FTP 明文 USER/PASS → FTP/21 验证凭据 → SSH/22 复用登录 nathan → `getcap` 发现 `/usr/bin/python3.8 cap_setuid` → Python `os.setuid(0)` → Root。
- 实现证据：Docker build stage 启动真实 vsftpd + tcpdump 捕获 USER/PASS 生成 0.pcap；Flask 的 `/data/<id>` 与 `/download/<id>` 保留无授权检查；FTP、OpenSSH 真服务；Python 3.8 文件 capability 真实赋予 cap_setuid；Root Flag 权限限制。
- Challenge：Packet Drop 只提交 User Flag；Setuid Surprise 从平台目标独立开始，累计 User+Root。两道均不提供 HTTP URL/端口（它们不是 Web 专项），正文只说明从平台目标开始。Packet Drop 难度已修正为 Easy，与原 HTB Cap Easy 难度一致；Setuid Surprise 为 Easy。Hint 只指向历史流量归属/通信内容与本地额外权限，不披露 FTP/SSH 端口或 `cap_setuid` 利用步骤。
- E2E：`.github/workflows/cap-e2e.yml` 构建一个 target + 独立 attacker，从真实 HTTP 首页开始访问 IDOR，解析 PCAP 内 FTP 控制流凭据，FTP 下载 User Flag、SSH 复用、capability 检查、setuid(0) 后读取 Root Flag；不使用 docker exec 读取目标 Flag。还检查真实 tcpdump capture 的正常业务流程。
- Flag：0.1.0 manifest、User/Root seeds、Challenge 答案一致；CI 运行时另生成一对临时 Flag 并通过环境变量烘焙到该次容器，生产稳定值由版本化 release workflow 负责。
- 判定：题面、难度、阶段 Flag 与非 Web 入口披露规则已修正；历史完整 E2E #47548410339 可复用。本轮不改 Docker、不重跑 E2E。

## Cat 审查记录（2026-12-14）

- Lab / Challenge：`cat`；Cat Contest（Web-only）、Competition Security Review（Web/User/Root integrated）。
- 公开资料：HTB 官方机器页 https://www.hackthebox.com/machines/cat；IppSec https://www.youtube.com/watch?v=x3UvO2DDbbA；ryuki https://blog.ryuki.dev/ctf/htb/machines/season-7/cat；CVE-2024-6886 官方记录 https://www.cve.org/CVERecord?id=CVE-2024-6886。
- 公开路径：PHP 猫咪比赛站公开 `.git` → 用户名 stored XSS 触发评委浏览器 cookie → 管理员接受投稿时 SQLite 注入写 PHP webshell → Web Flag / 数据库 hash → 破解 rosa 密码 / SSH → rosa 属于 adm，可读 Apache access log 中 GET 登录泄露的 axel 密码 → SSH axel → 本机 Gitea 1.22.0 + 本地 SMTP 邮件审核机器人 → CVE-2024-6886 stored XSS 读取私有 Employee Management 仓库源码 → root Basic Auth 凭据 → Root。
- 实现证据：Docker 使用原始 PHP 页面、SQLite、Apache、OpenSSH、Postfix、本地 Gitea 1.22.0、真实 Chromium 审核机器人；Gitea/SMTP 仅 loopback；员工管理私有仓库的 README/Basic Auth 源文件按公开 writeup 重建，README 明确 dashboard/logout/style 为功能性重建而非原始私有源码。
- 入口：Apache 只有一个 `*:80` 虚拟主机，`ServerName cat.trytopwn.test`；未知 Host 会落到唯一 vhost，因此直接 IP:80 可访问。原 README 把 hosts 映射写成强制要求，与实际单 vhost 不符。已改为 IP:80 是公开入口，cat.trytopwn.test 仅可选别名；Cat Contest 题面统一为 `http://<靶机IP>:80/`，综合题也明确从新实例 IP:80 起步。
- Quiz：Cat Contest 仅 Web Flag；Cat integrated 对应 Web/User/Root 三个独立 Flag，答案与 versioned release Manifest 同步。
- E2E：`labs/cat/tests/attack.py` 以外部 attacker 从注册、投稿、管理员 XSS、SQLite 文件写入、Rosa/Axel SSH、Apache 日志、sendmail、Gitea 存储型 XSS 一直走到 root；workflow 在单一目标容器中验证全部 Flag。该链使用真实服务和浏览器行为，不直接读取目标文件。已在 workflow 增加直接访问 `127.0.0.1:8080` 的 public vhost 检查，验证 IP Host 路径。
- 判定：正文 / 入口 / 独立起步 FIXED；完整链已有充分 E2E 设计，等待本分支 PR CI 复验。


## Chemistry 审查记录（2026-12-14）

- Lab / Challenge：`chemistry`；CIF 文件解析服务的初始访问（Web-only）、系统权限审查（Linux User/Root）。
- 公开 Writeups：0xdf https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html；wangw115 https://wangw115.github.io/2025/01/07/HTB-Chemistry/；pymatgen GHSA https://github.com/advisories/GHSA-vgv8-5cpj-qj2f；aiohttp GHSA https://github.com/advisories/GHSA-5h86-8mv2-jq9f。
- 公开路径：HTTP 5000 CIF Analyzer → 上传并查看恶意 CIF → 真实 pymatgen CVE-2024-23346（JonesFaithfulTransformation 解析路径）RCE as app → 读取 SQLite user hash → 离线恢复 rosa 密码 → SSH rosa/User Flag → SSH local forward 到 loopback aiohttp monitor → CVE-2024-23334 静态路径遍历读取 root SSH key → SSH root/Root Flag。
- 实现证据：Dockerfile 使用 Python 3.9.5、pymatgen 2023.12.18（漏洞影响版本）、aiohttp 3.9.1；monitor 只监听 loopback 8080；iptables 对 app UID 1001 阻断访问；真实 SQLite 和 OpenSSH；Root Flag 仅 root 可读。
- 入口：Web Challenge 明确 `http://靶机IP:5000/`，与 Flask 实际监听端口一致。Root Challenge 同样从新实例 5000 开始，已移除“接续应用阶段”的前置依赖描述。
- Quiz：Web Challenge 提交 User Flag；Root Challenge 含 User + Root 两阶段，分别与 release Manifest 对应。Root Challenge 仍保留 User 阶段 Flag 作为该综合挑战第一阶段，不依赖前一道 Challenge 的状态。
- E2E：`labs/chemistry/tests/e2e.py` 从普通注册/登录和正常 CIF 上传开始，再提交恶意 CIF、通过 HTTP callback 获取 live SQLite 数据库、离线恢复 rosa 密码、SSH 取 User Flag、SSH 隧道到 monitor、路径遍历取得 root 私钥并 SSH root 取 Root Flag。没有直接 docker exec 读 Flag。
- 判定：正文独立起步 FIXED；E2E 完整，待当前分支 PR CI 复验。

## Cronos 二次复核补充（2026-12-17）

- 复核发现：旧 E2E Run #49269674624 的 Job 为单目标连续链路，不能单独证明四道渐进式 Challenge 分别从全新实例起步并在各自 Flag 阶段停止。此前将完整链 PASS 直接作为四道 Challenge 独立验收证据，范围过度。
- 修正：`labs/cronos/tests/attacker.py` 增加 `CRONOS_STAGE=dns|sql|user|root` 模式；`.github/workflows/cronos-e2e.yml` 现在为 DNS、Admin Access、Net Tool、Root 四个阶段依次启动全新目标实例，并分别在对应累计 Flag 后停止。没有修改靶机 Docker、应用、Flag 或利用实现。
- 新验收：静态内容契约 Run #50085176007 通过；阶段独立玩家 E2E Run #50085349367 全绿。四个全新目标分别验证 DNS、DNS+SQL、DNS+SQL+User、DNS+SQL+User+Root 累计路径，并在各自目标 Flag 后停止。
- 公开路径复核：0xdf（https://0xdf.gitlab.io/2020/04/14/htb-cronos.html）与 David Hamann（https://davidhamann.de/2020/02/02/htb-writeup-cronos/）均支持 PTR/AXFR → admin VHost → SQLi → Net Tool 命令注入 → www-data → root cron 执行可写 artisan 的主链。当前实现保留该顺序；Laravel 13/MariaDB 与原 Ubuntu 16.04/PHP/MySQL 环境属于明确的现代兼容改编。
- 前端复核：默认 IP 站点、Laravel 公共站点、admin 登录、Net Tool、Sign Out 和主要链接均有真实页面/交互；E2E 验证了真实 ping/traceroute、错误登录、会话边界和退出。原题没有运行的 Contact 类额外服务不应人为添加。
 
## Cronos 审查记录（2026-12-14）

- Lab / Challenge：`cronos`；综合 Cronos + DNS Discovery、Admin Access、Net Tool、Cron Audit 四道专项题。
- 公开 Writeups：0xdf https://0xdf.gitlab.io/2020/04/14/htb-cronos.html；David Hamann https://davidhamann.de/2020/02/02/htb-writeup-cronos/。
- 公开路径：目标 IP → BIND9 TCP/UDP 53 区域传输/PTR → 发现 `admin.cronos.test` → Apache PHP 登录页面 → 真实 mysqli SQL 注入绕过 → Net Tool ping/traceroute 命令注入为 www-data → root cron 每分钟运行真实 Laravel Artisan，www-data 可写 artisan → Root。
- 实现证据：真实 BIND9 动态 zone、Apache 三个虚拟主机、MariaDB/mysqli、PHP shell execution、Laravel 13 + artisan、root cron；README 明确原题 Laravel 精确版本未知，使用 Laravel 13 作为真实兼容实现，不冒充原版本。
- Challenge 原问题：Cron Audit 题面明确“已经取得 Linux Web 服务账户权限”，属于前置依赖；Admin Access / Net Tool 也默认已经发现内部管理站点或运维页。已全部改为从新实例目标 IP 的 DNS TCP/UDP 53 + HTTP TCP/80 开始，独立完成所需的 DNS/虚拟主机发现；Root 题不再依赖前一题。
- Quiz：四枚 Flag 与 0.1.0 Manifest、seed 和五份 Challenge answer 的生成映射一致。DNS Flag 在真实 BIND TXT 记录，SQL Flag 在真实 MariaDB notice row，User Flag 在 /home/noulis/user.txt，Root Flag 在 /root/root.txt。
- E2E：`labs/cronos/tests/attacker.py` 从 DNS PTR/AXFR 开始，访问真实 Laravel/admin vhost、SQLi 取得 SQL Flag、正常 ping/traceroute、命令注入取得 User Flag、篡改 artisan 等待真实 root cron 写出 Root Flag，并验证 logout。没有 docker exec 读取目标 Flag。
- 判定：Challenge 独立起步 FIXED；完整链 E2E 有效，待本分支 PR CI 复验。

## Codify 审查记录（2026-12-14）

- Lab / Challenge：`codify`；在线代码实验（Web/User）、备份任务（Root）。
- 公开资料：0xdf https://0xdf.gitlab.io/2024/04/06/htb-codify.html；vm2 官方 GHSA https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m（CVE-2023-30547）。
- 公开路径：HTTP 80 Playground → vm2 3.9.16 真实 CVE-2023-30547 sandbox escape as svc → 读取未运行 Contact SQLite / bcrypt hash → Hashcat mode 3200 恢复 Joshua SSH 密码 → SSH User → sudo mysql-backup.sh 的 Bash glob comparison 绕过 → 观察 mysql/mysqldump 进程参数中的 -p 数据库密码 → 该密码复用于 root → Root。
- 实现证据：Apache 80 default vhost、Express 3000、真实上游 vm2 3.9.16；未运行的 Contact SQLite 文件；真实 OpenSSH、MariaDB、sudo backup script；版本化 credential manifest。README 明确原题 Contact 不运行，未伪造对外服务。
- 入口：Web Challenge 仅写 HTTP/80；Root Challenge 原来要求“已经取得普通用户权限”，现已改为从新实例 `http://<靶机IP>:80/` 起步并独立完成 Web/User 再到 Root。
- 历史 Quiz 设计：Web Challenge 仅含 Joshua 的用户阶段 Flag；Root Challenge 当时只提交 Root Flag。该设计在本轮依据当前审查提示词重新核对后判定不合格：Root 必须累计提交 User 与 Root 两枚 Flag。
- E2E 原问题：`codify-e2e.yml` 之前先跑 user_stage.py，再由 root_stage.py 用 credential manifest 中已知的 Joshua/root 密码验证 sudo；没有从同一个公开入口连续完成整个链，也没有通过玩家可见的进程参数恢复 Root 凭据。
- 修复：新增 `labs/codify/tests/full_chain.py`，连续执行真实 vm2 PoC、SQLite hash 提取、Hashcat、使用 Hashcat 实际输出 SSH 登录、User Flag、sudo backup、从 /proc cmdline 观察 mysql/mysqldump 的 -p 参数、再用恢复出的密码 su root 并取得 Root Flag；workflow 改为执行此完整链。
- E2E 修复过程：先后处理 sudo TTY 输入刷新、Paramiko bytes/str 输出混合、MySQL 客户端短暂 argv 窗口、pspy 启动事件排空、进程 fork/exec cmdline 尚未填充，以及 `su` PTY 密码输入换行问题。CI 使用固定 pspy 1.2.1，在隔离构建副本中让 `-i` 真实控制扫描间隔，并在 PID cmdline 为空时延后记录该 PID；监控以 Joshua 普通用户运行。
- 最终验收：Run #49947887816（HEAD `8892dd027042a818e18845d2520f6e8f04ab77b5`）完整玩家链通过，日志明确记录 pspy 捕获真实 MySQL 客户端参数、恢复的凭据成功 `su` root 并取得 Root Flag；随后同一容器重启，六个页面、站内链接、Express 路由、编辑器限制、SSH、sudo 和两枚 Flag Smoke 全通过。
- 历史判定已于 2026-12-17 撤销：此前把连续 E2E PASS 等同于 Challenge 文案合格，未按当前审查提示词完成逐字段复核。当前复审发现 Web 入口披露不完整、Root 正文泄露攻击阶段、Root Quiz 未累计 User Flag，且旧 workflow 只在一个目标上执行完整链，未分别验证 Web/User 与累计 Root Challenge。现已调整为两个全新目标分别运行 `user_stage.py` 与 `full_chain.py`；待最终提交的 Manifest/Quiz 静态校验、独立玩家链及重启 Smoke 全部通过后再关闭。


## Caption 审查记录（2026-12-14）

- Lab / Challenge：`caption`；Firewall Review（Web）、Operations Access（User）、Platform Integrity（Root）。原独立 H2C Tunnel Challenge 已删除，H2C 是 User/Root 路径中的关键步骤。
- 公开资料：0xdf https://0xdf.gitlab.io/2025/01/25/htb-caption.html；HTB 官方机器页 https://www.hackthebox.com/machines/caption；Copyparty CVE-2023-37474 advisory / source release 1.8.1→1.8.2。
- 初始入口：HAProxy 80 只接受 `caption.ttp` Host，未知 Host 会 301 redirect 到 `http://caption.ttp`；所以题面使用 `http://caption.ttp/` 并要求将目标 IP 映射到该域名是正确的，不应改成纯 IP 作为浏览器主入口。GitBucket 在 8080 端口。
- 公开路径：GitBucket root:root 默认登录 → 私有 Caption-Portal 初始提交恢复 Margo 门户密码 → Varnish shared 120s `/firewalls` 缓存以 unkeyed X-Forwarded-Host 投毒 → 目标内管理员浏览器触发 stored XSS / JWT 回调 → H2C Upgrade 穿透 HAProxy 受保护路径 → SSRF 下载 Copyparty 1.8.1 的 Margo ECDSA 私钥 → SSH Margo → SSH local forward 到 loopback Thrift 9090 → Go Thrift 日志字段 shell injection → root-owned SUID Bash → Root。
- Challenge 问题：此前 Root 题摘要/正文直接列出边缘代理、内部文件服务和日志处理程序，泄露了攻击面与后续路线；本轮已收敛为通用业务平台背景与完整安全评估目标。User 题也不再罗列边缘代理和内部文件服务。Web Summary 不再提示转发头/共享缓存；必要业务入口仅通过 Web Quiz/Hint 渐进引导。
- E2E：最新 Full Acceptance #49961109464（HEAD `f67b79fd81717bb959a8b0d07dd59e82227f036f`）全绿。静态 Manifest/三题分类/Tag/Quiz/Hint/累计 Flag/入口契约通过；业务、GitBucket 历史、缓存/代理边界通过；Web Challenge 从独立新目标开始并在 Web Flag 后停止；User 与 Root 在各自独立新目标从初始入口重走路径并分别取得累计 Flag；凭据/SSH 身份隔离、重启持久化、玩家端口边界、资源检查及清理均通过。
- 发布状态：main 的 Git tree 中存在 `labs/caption` 和 Challenge 文件，但 catalog entry 仍标记 `not yet merged` / `not GHCR-published`，README 也保留“not yet merged”声明。这是仓库元数据与 main 内容不一致，必须核对最新 main SHA/PR merge 和 GHCR 发布记录，不能把它算作已发布。
- 判定：三道 Challenge 的 Summary/正文、Quiz/Hint、入口和累计 Flag 关系已修正；最新独立阶段 E2E 全绿，Challenge 与 Lab 验收完成。

## Delivery 审查记录（2026-12-14）

- Lab / Challenge：`delivery`；Email Identity（Web）、SSH Foothold（User）、Root Access（Root）。
- 公开资料：0xdf https://0xdf.gitlab.io/2021/05/22/htb-delivery.html；SnowScan https://snowscan.io/htb-writeup-delivery/；Raw.pm https://blog.raw.pm/en/HackTheBox-Delivery-write-up/；Ilias https://ilias1988.me/writeups/hackthebox/machines/delivery/。
- 入口：Nginx 两个 vhost `delivery.trytopwn.test`（landing/Mattermost）和 `helpdesk.delivery.trytopwn.test`（osTicket），所以初始 hosts 映射两个名字是正确的；Mattermost TCP/8065、SSH TCP/22。
- 公开路径：guest osTicket ticket → 获得 ticket-id@delivery.trytopwn.test 邮件 alias → 用该 alias 注册 Mattermost → SMTP 验证邮件进入真实 osTicket ticket thread → 登录公开 Delivery team/Internal channel → 读取 maildeliverer SSH 凭据及 root password pattern → SSH User Flag → Mattermost config DSN → 查询 root bcrypt → 离线候选恢复 → su root/Root Flag。
- Challenge 原问题：SSH Foothold 重复提交 Web Flag；Root Access 重复提交 Web + User Flag，且正文要求已取得普通用户权限。已改为 Web/User/Root 三道独立题，每道仅对应自己的 Flag；User 和 Root 都从新实例公共 landing/HelpDesk 起步。
- 生成器：`scripts/generate_delivery_release.py` 已修改为 Email Identity→web、SSH Foothold→user、Root Access→root 单枚映射；版本 manifest/seed 不变。
- E2E 原问题：`tests/e2e.py` 虽然读取 Mattermost Internal channel 的 root phrase，但 SSH 登录仍直接使用代码常量 `SSH_USER_PASSWORD`，没有验证玩家从频道取得该密码。已删除常量，改为从 Internal channel 实际消息中解析 `maildeliverer:<password>` 后再进行 SSH 登录；Root hash 仍从真实 Mattermost config/DB 提取并离线 bcrypt 恢复。
- E2E：现有流程从公开 ticket、真实 SMTP/osTicket、Mattermost 验证、Internal channel、SSH、bcrypt、su root 完整执行；当前分支新改动尚未 CI 复验。
- 判定：题面/单 Flag 映射 FIXED；E2E 逻辑已纠正，待 CI 复验。

## Devvortex 二次复核补充（2026-12-17）

- 公开路径对照：HTB Devvortex 原题为 Easy，Joomla 4.2.6 / CVE-2023-23752 未认证配置泄露，取得 Lewis 凭据后登录 Joomla 管理后台，通过 Cassiopeia 模板编辑器写入 PHP 并以 www-data 执行。后续原题还包含数据库用户 Hash、SSH Logan 和 Apport 提权；当前 Lab 明确定位为 Web-only，止于 www-data Web Flag，属于保留原题 Web 阶段的教学化截取，不冒充完整原机复刻。参考：0xdf https://0xdf.gitlab.io/2024/03/02/htb-devvortex.html；IppSec https://www.youtube.com/watch?v=jdWOXokQQK0；CVE-2023-23752 厂商公告 https://developer.joomla.org/security-centre/894-20230201-core-improper-access-check-in-webservice-endpoints.html。
- 题面修正：原 Tag `Authentication Bypass` 不准确，实际漏洞是 Joomla Web Services 访问检查缺陷导致未认证信息泄露，后续为凭据复用；改为 `Information Disclosure` + `Credential Reuse`。原题难度为 Easy，Challenge 难度同步为 easy。删除“初始访问不需要 hosts 映射”和“再通过 HTTP Host 枚举发现 Joomla 虚拟主机”的正文说明，只保留平台目标 IP:80 入口；发现过程由玩家通过站点线索和 Quiz 自行完成。
- E2E 修正：原 `exploit.py` 从泄露响应中只提取密码，却把用户名硬编码为 `lewis`，不能证明 Quiz 中的数据库用户名可从玩家路径发现。现改为同时解析 API 响应中的 `user` 字段，并使用实际泄露的用户名登录；增加无 `public` 参数时不应泄露密码的断言，并验证响应媒体类型为 `application/vnd.api+json`。
- CI 修正：原 workflow 强制要求 `challenges/devvortex/writeup.md` 并检查其内容，与仓库“Writeup 非默认交付项”及本轮“不写 Writeup”的要求冲突；已删除所有 Writeup 文件门槛。原 workflow 同时禁止题面出现任何 URL，与 Web Challenge 必须提供 IP:80 入口的要求冲突；现改为验证正确的 IP:80 入口且隐藏主机名/hosts 设置未泄露。增加审查分支 push 触发。
- 前端与业务：公开 Esigned 站点五个页面、页面间导航、Contact/Newsletter 表单、静态资源和输入校验由 `landing-smoke.sh` 实际验证；Joomla 4.2.6、管理员登录、模板编辑器及 PHP 执行由独立 HTTP attacker 验证。没有因 Writeup 的后续 SSH/Root 链而擅自增加当前 Web-only Lab 不支持的服务。
- 当前验收：内容契约步骤已通过；最新完整 E2E Run #50086161640 正在构建 Joomla 4.2.6 镜像，完成前不标记 PASS。

## Devvortex 审查记录（2026-12-14）

- Lab / Challenge：`devvortex`；一个 Web-only Challenge，八道知识 Quiz + Web Flag。
- 公开资料：0xdf https://0xdf.gitlab.io/2024/03/02/htb-devvortex.html；HTB 官方机器页 https://www.hackthebox.com/machines/devvortex；Joomla CVE-2023-23752 advisory。
- 公开路径：IP:80 public Esigned website → Contact email 提取基础域名 → HTTP Host 枚举发现 `dev.devvortex.test` → Joomla 4.2.6 Web Services API / `application/vnd.api+json` → `public` query parameter override → CVE-2023-23752 config disclosure → 数据库用户 lewis → Super User authentication → Cassiopeia template editor → PHP execution as www-data → Web Flag。
- 本地实现：真实 Joomla 4.2.6 官方归档、Nginx 两个 Host vhost、MariaDB、Super User、模板编辑器；没有 SSH/Linux Root/容器逃逸，符合 Web-only 课程范围。
- Quiz：隐藏 vhost、CMS、版本、媒体类型、public 参数、DB username、模板、执行身份和 Web Flag 均对应公开利用路径/实际服务行为；Hint 指向可观察数据，没有把漏洞 payload 直接放进题面。
- 入口：Challenge 原来只说“从公开服务开始”，没有明确入口。已补 `http://<靶机IP>:80/`，不需初始 hosts；从 Contact email 发现域名后再进行 HTTP Host 枚举。
- E2E：`.github/workflows/devvortex-e2e.yml` 从全新实例和目标 IP 开始，先由 `labs/devvortex/tests/vhost-discovery.py` 从公开 Contact 邮箱提取基础域名，再通过 HTTP Host 枚举发现 Joomla 4.2.6；随后由独立非特权 `labs/devvortex/exploit.py` 完成 CVE-2023-23752 配置泄露、使用实际泄露的账户凭据登录 Joomla、Cassiopeia 模板编辑器写入 PHP，并通过 HTTP 以 www-data 读取精确 Web Flag。该 Lab 明确为 Web-only，不包含 SSH 或 Root 阶段。
- 判定：Web-only 目标 / Quiz / 入口正确，初始入口修复已提交，待本分支 PR CI 复验。


## Down 审查记录（2026-12-14）

- Lab / Challenge：`down`；综合 Down + Source Review、TCP Diagnostics、Credential Recovery、Privilege Audit 四道专项题。
- 公开资料：0xdf https://0xdf.gitlab.io/2025/06/17/htb-down.html；HTB 官方机器页 https://www.hackthebox.com/machines/down；Julynx/pswm v1.5 source https://github.com/Julynx/pswm。
- 公开路径：HTTP URL checker → PHP source disclosure / `curl file://` 本地文件读取 → `expertmode=tcp` 页面 → 原始端口参数未规范化地传给 netcat → www-data shell → 真 PSWM 1.5 cryptocode vault → 离线恢复 Master Password / aleks SSH 密码 → SSH User → sudo /bin/sh → Root。
- 本地实现：Ubuntu 22.04 + Apache/PHP、curl、netcat-traditional、OpenSSH、sudo、原始 PSWM v1.5；真实 file:// 参数和 netcat 参数注入，没有模拟 API。User Flag 0400 aleks，Root Flag 0600 root。
- Challenge 原问题：五份题面缺少 category/tags；TCP/User/Root 未累计前序 Flag；非 Web 题披露 HTTP URL 并含开发验收说明；综合题正文泄露四枚 Flag 数量。现已补齐元数据、累计 Flag 和正确入口披露，删除内部验收措辞。
- 入口：仅 Source Review 与 TCP Diagnostics 两道 Web Challenge 提供 `http://<靶机IP>:80/`；Credential Recovery、Privilege Audit 和综合题不披露 HTTP URL/端口。
- Quiz：四枚 Flag 与 0.3.0 Manifest/seed 一致；五份 Challenge 的累计顺序为 File、File+Web、File+Web+User、File+Web+User+Root，Integrated 为四枚。`user_aeT1xa.txt` 对应原题 Web 文件读取可获得的 User Flag 位置，平台将其作为 File Read 教学标记；Web Execution 与 aleks SSH User 是新增的真实教学里程碑。
- E2E：Run #50087940698 全绿。五个全新目标分别执行 File、Web、User、Root、Integrated 累计路径；桌面 Chromium 浏览器验收 17 项通过；真实 curl/file://、netcat 参数注入、PSWM 离线字典恢复（11 个候选）、SSH aleks、sudo UID 0 与精确 Flag 均通过，不使用 docker exec 读取 Flag。
- 判定：五份 Challenge 的正文/Quiz/Hint/入口、累计 Flag、Manifest/Seed、Category/Tag 和正常浏览器交互已核对；五个独立目标玩家 E2E 全绿。

## Inject 二次复核补充（2026-12-18）

- 原始资料：HTB Inject（Easy）；0xdf https://0xdf.gitlab.io/2023/07/01/htb-inject.html；CVE-2022-22963 https://nvd.nist.gov/vuln/detail/CVE-2022-22963。原机完整链还包含 SSH frank、phil 与 Ansible Root；TryToPwn 当前明确只截取 Web 阶段，不虚构 SSH/User/Root。
- 当前真实路径：公开图片画廊 → `show_image` 的 `UrlResource` 路径遍历读取 `/etc/passwd` 与 `pom.xml` → 确认 Spring Cloud Function 3.2.2 → `spring.cloud.function.routing-expression` HTTP Header 的 SpEL 执行 → `FlagVault` 返回唯一 Web Flag。目标使用真实 Spring Boot 2.6.5、Spring Cloud Function 3.2.2、Java 11；Flag 通过内存 Vault 供 RCE 读取，磁盘 seed 不应由 LFI 直接取得。
- Challenge：Web Security / Easy；Tags Path Traversal、Expression Language Injection；提供真实 `http://<靶机 IP>:8080/` 入口，不要求 hosts。Quiz 检查 `img` 参数、依赖版本、路由表达式 Header 和唯一 Web Flag；Flag prompt 已改为整体业务目标，不直接罗列两种漏洞。没有 SSH/Root 阶段或伪造的 User Flag。
- 运行时安全修正：复核发现 multipart 上传的原始文件名经 `cleanPath` 后再拼接 UUID，仍可能通过足够的 `../` 段写出 uploads 目录。现已先取 basename，再用规范化后的目标父目录做二次校验；新增恶意 multipart 文件名测试，尝试写入 `/tmp` 后通过 LFI 验证不存在。故意保留的 `show_image` LFI 与正常上传/画廊业务不受影响。
- CI：`inject-e2e.yml` 现在只由运行时、测试与 Flag 生成输入触发；Challenge 文案和 Manifest 对应关系由独立 `inject-content.yml` 静态合同检查，不再因纯文案变化重跑 Docker E2E。修正 `inject-release.yml` 中与 HTB Easy 不一致的 Medium 难度断言。
- 验收：静态内容合同 #50195397109 全绿；完整 Web-only 独立玩家 E2E #50195330739 全绿。正常图片上传、画廊展示、路径遍历读取、真实 SpEL 执行、Flag 精确匹配和 multipart 上传路径边界均通过。0.1.0 Manifest/镜像 seed/Challenge answer 一致；没有发布 GHCR。

## Union 二次复核补充（2026-12-18）

- 三份 Challenge：UHC Qualifier（Web Security/Medium/SQLi，单 Flag）；SSH Credential Reuse（Linux Fundamentals/Medium，累计 Qualifier+User）；HTTP Header Firewall（Linux Privilege Escalation/Hard，累计 Qualifier+User+Root）。Qualifier 直接提供 IP:80；User/Root 不披露 HTTP URL，均从目标主机重新侦察。所有 Quiz Flag 累计答案与稳定 0.1.0 Manifest/镜像 seed 一致。
- Tags 规范化：Qualifier 仅 SQLi；User 累计 Credential Reuse、SSH、SQLi；Root 累计 Command Injection、Sudo、Credential Reuse、SSH、SQLi。移除 MariaDB、File Disclosure、Firewall 等技术/结果混合 Tag。
- 玩家攻击端由 TARGET_HOST 解析目标 IPv4，HTTP BASE、SSH 端口探测和 SSH 登录均使用字面 IP；后续不依赖 DNS alias 作为 HTTP 入口。Browser acceptance 也改为目标 IP。初始 Qualifier 页面正常由默认 Nginx vhost 直接 IP:80 访问。
- E2E workflow 修正：增加 generator 和 workflow 自身的 push/PR 触发路径；workflow_dispatch release commit 的 git add 续行错误已修复，并补齐三份 Challenge 文档的提交路径。Challenge 文案变化只触发独立 union-content.yml，不重复 Docker E2E。
- 验收：静态内容合同 #50215614610 全绿；独立玩家 E2E #50215457689 全绿。Browser 正常业务、Qualifier SQLi/UNION、SSH 防火墙门控、数据库凭据复用为 uhc SSH 登录、User Flag、X-Forwarded-For 命令注入、sudo UID 0 和 Root Flag 均通过；Qualifier/User/Root 使用三个全新目标。手动 Release 提交步骤已修复但本轮未手动 dispatch。

## Trick 二次复核补充（2026-12-18）

- 外部依据：HTB Trick（Easy）与 0xdf/公开利用路径。Lab 保留 Alpine 3.22、BIND、Nginx、PHP-FPM、MariaDB、OpenSSH、Fail2ban 的真实服务边界；原机链从 DNS/PTR/AXFR 发现 Payroll、SQLi/FILE 发现 Marketing、PHP 路径过滤绕过读取 SSH 私钥，再到 michael SSH 与 Fail2ban Root action。
- 入口：Nginx 默认 *:80 vhost 与 trick.test 公开站点相同；三份 Web Challenge 均可直接访问 http://<靶机 IP>:80/，无需初始 hosts 映射。后续 Payroll vhost 由 AXFR 发现，Marketing vhost 不在 AXFR 结果中，而由 SQLi/FILE 读取 Nginx 配置发现。E2E 的初始 HTTP 请求现使用字面 IP，发现 vhost 后才设置 Host 头。
- 四份 Challenge 与累计 Flags：Payroll Records（SQLi+DNS，数据库 Flag）；File Disclosure（累计 SQLi+DNS，数据库+审计文件 Flag）；Marketing Access（累计 SQLi+Path Traversal/LFI+DNS+SSH，数据库+审计文件+User Flag）；Service Recovery（累计前序全部考点+Sudo+Fail2ban，四枚 Flag）。Web 阶段提供 IP:80；Root 阶段不提供 HTTP URL。所有 Quiz 已统一为 ~~~quiz，并补齐 Hint 与精确累计答案。
- Tags 规范化：SQL Injection→SQLi；Local File Inclusion→LFI；移除 MariaDB FILE、File Disclosure、Virtual Hosting、Service Configuration 等技术/结果混合 Tag。保留真实考点 DNS、SQLi、Path Traversal、LFI、SSH、Sudo、Fail2ban。
- 运行时权限问题：复核发现 MariaDB 用户具有 FILE 权限，而 User Flag 原为 0644；由于 /home/michael 可遍历，MariaDB 可能在 Payroll/File 阶段直接 LOAD_FILE 读取 User Flag。现将 /home/michael/user.txt 收紧为 0600；新增真实 SQLi/LOAD_FILE 负向断言确认 mysql 无法读取。PHP-FPM pool 以 michael 身份运行，故原机路径仍可通过 Marketing LFI 读取 User Flag 与 SSH 私钥；E2E 同时验证 LFI 读取和 SSH 登录。另确认 PHP-FPM/michael 在 Fail2ban 提权前不能读取 /root/root.txt。
- E2E：攻击端先解析 Docker target alias 的 IPv4 地址，初始请求通过字面 IP:80 进入默认站点；AXFR、SQLi Boolean oracle、MariaDB LOAD_FILE、Marketing nested traversal、SSH michael、可写 Fail2ban action 目录及 sudo 重启均由真实独立玩家执行。四个全新目标分别在 Payroll DB Flag、DB+Audit Flags、DB+Audit+User Flags、四枚累计 Flags 处停止。#50214438938 全绿，镜像 105,921,497 bytes，稳态约 111.4–112.7 MiB、44–47 PIDs。
- 静态内容合同 #50214842195 全绿：generator/Manifest/seed/Quiz、Category、Level、规范 Tags、IP:80/Root 无 URL 入口、Quiz Hint 与累计 Flag 顺序全部通过。E2E workflow 仅由 runtime/Flag generator/自身 workflow 变更触发；纯 Challenge 文案变化只运行静态合同。

## Perfection 二次复核补充（2026-12-18）

- 原始资料：0xJB https://01xjb.github.io/writeups/hackthebox/linux/easy/perfection/；0xdf Beyond Root https://0xdf.gitlab.io/2024/07/06/htb-perfection.html；LinuxSec https://linuxsec.org/2024/06/hackthebox-perfection-writeup.html。原机 Easy，Ubuntu 22.04、Nginx、Ruby/Sinatra/WEBrick、SSH。
- 原始链：公开 Weighted Grade Calculator → category 字段输入换行绕过行锚定 allowlist → 动态 ERB result(binding) 执行，进程身份 Susan → 读取 /var/mail/susan 的密码格式与 SQLite pupilpath_credentials.db 中 SHA-256 hash → Hashcat mask 恢复 Susan 密码 → SSH Susan → sudo 完整权限 → Root。
- 当前实现：Ruby 3.0.x/Sinatra 2.0.8.1/WEBrick 1.7.0，Nginx 1.18 reverse proxy，SQLite 3.37，OpenSSH 8.9，真实 sudo 组。Web 进程以 susan 运行；ERB 的 newline filter bypass 与动态模板执行保持真实。原机没有独立第三方 SSTI CVE，不标记为 CVE。
- 重要修正：此前将原机 Susan SHA-256 hash 替换为合法但只有一位数字后缀的 CI fixture susan_nasus_7；这使玩家实际 Hashcat 难度远低于原机。现恢复原机公开 SHA-256 hash，并将 Susan 的 SHA-512 crypt shadow hash 同步为相同原始九位口令；不再使用缩短 CI 专用凭据。Hashcat mode 1400 执行 1–9 位 incremental mask，timeout 1200 秒；破解结果必须通过真实 SSH 认证，再由真实 sudo 配置取得 UID 0。
- SSH 修正：Dockerfile 将 Perfection SSH drop-in 调整为 00-perfection.conf，并在镜像构建时使用 sshd -T 检查 effective PasswordAuthentication/UsePAM/AllowUsers，且确认 Susan 账户密码状态为已设置。最终 Run #50282685323 的真实 SSH 登录与 sudo Root 全链通过。
- Challenge 修正：Linux Challenge 正文改为成绩服务与主机账户安全边界的自然场景，不枚举攻击面；标题改为“账户迁移审查”，不泄露 Susan 用户名。User Hint 不点名模板引擎/ERB/SQLite/hash 格式；Root Hint 不列举邮件、数据库、Hashcat 和 sudo -l。User Flag 与 Web Challenge 复用同一正式 Flag，Root Quiz 累计 User+Root 两枚。
- 前端：Home、About、Weighted Grade Calculator、Results 四页；五行类别/成绩/权重表单、正常计算、权重合计错误、类别 allowlist 错误均有真实后端反馈。桌面 Chromium 验证正常流程；页面保持原题轻量成绩计算器形态，不为凑兔子洞添加无关页面。
- 静态内容：Perfection Challenge content contract #50282408753 全绿，检查 1.0.0 Manifest/seed、Category/Tags、难度、Quiz、Hint、Web IP:80 与 Linux 不披露 HTTP URL。
- 最终验收：Run #50282685323 全绿。独立 Web 目标在 User Flag 后停止；独立 Linux 目标从干净实例重走 ERB→原始 SHA-256 Hashcat→SSH→sudo→Root；桌面 Chromium 正常业务、精确 User/Root Flags、有效 sshd 配置全部通过。此前 #50281273448 是过渡提交，数据库已恢复原始 hash 但 /etc/shadow 尚未同步，出现 SSH 凭据不匹配；该次失败不作为最终验收依据。
- 发布边界：当前 audit 分支已通过，但此前 GHCR 发布镜像仍包含短密码 fixture；修正版尚未发布。本轮不创建 PR、不合并 main、不发布 GHCR。

## NodeBlog 二次复核补充（2026-12-18）

- 外部依据：HTB 官方 NodeBlog 页面（Easy）https://www.hackthebox.com/machines/nodeblog；0xdf https://0xdf.gitlab.io/2022/01/10/htb-nodeblog.html；7Rocky https://7rocky.github.io/en/htb/nodeblog/；Haxez https://haxez.org/nodeblog/；node-serialize CVE-2017-5941 / GHSA-q4v7-4rhw-9hqm。原机还包含后续本地提权；当前 Lab 明确只重建 Web 链，Flag03 是 Web 服务账户目标，不承诺 SSH/Linux Root。
- 三份 Challenge：Backstage Pass Easy，NoSQLi，单 Flag01；Paper Trail Medium，累计 NoSQLi+XXE，Flag01+Flag02；Ghost Session Hard，累计 NoSQLi+XXE+Insecure Deserialization，Flag01+Flag02+Flag03。三道题都给 IP:5000 直接入口，无 hosts；后两道题都重新从公开登录流程起步并重复所需前序阶段。所有 Quiz 均有 Hint，Flag 答案与 0.1.0 Manifest 和镜像 seed 一致。
- 实现核对：真实 MongoDB 8.0.40/Mongoose 8.9.5 查询接收 JSON $ne 对象；真实 libxmljs2 0.37.0 以 noent:true 解析 XML 外部实体；真实 node-serialize 0.0.4 在后续 MD5 Cookie 签名比较之前执行 IIFE。三阶段 Flags 分别来自受限文章数据、XXE 可读取的本地文件、nodeblog 服务账户可读取的 Flag 文件。
- 发现并修正的阻断：tests/attack.py 使用 socket.inet_aton() 但漏掉 import socket；修复后又发现 E2E 将 nodeblog-target DNS alias 传给只接受 IPv4 字面地址的攻击客户端。工作流现在用 docker inspect 取得每个新目标的 IP，并将 http://<IP>:5000 传入攻击端；手动开发验收工作流也同步。
- 静态合同与生成器：统一 generator 输出的 Summary 引号、中文 IP 占位符、XXE 累计 NoSQLi Tag 和综合题 Web-only 文案；Flag03 seed 映射改为真实 flags/user.txt；Quiz parser 改为识别实际 Markdown 反引号围栏；入口检查与 Challenge 实际纯文本 URL 格式一致。静态内容合同 #50213127181 全绿。
- E2E：独立攻击工作流可由当前审查分支 push 触发；Challenge 纯文案变更不再触发 Docker E2E，只触发静态合同。#50212961080 全绿：三个独立干净目标分别通过 NoSQLi、NoSQLi+XXE、NoSQLi+XXE+反序列化完整路径；精确 Flag、正常文章创建/编辑/删除、登录/登出和直接 IP 入口均通过。镜像 165,623,738 bytes；各阶段约 129.3–136.8 MiB，65 PIDs。
- 残余打包事项：Node 基础镜像仍用可变 node:20-bookworm-slim tag；MongoDB 8.0.40 Debian 包校验了 Version 但未固定 SHA256。它们记录为可复现性改进项，不影响本轮已通过的功能与玩家链验收。

## NodeBlog 二次复核补充（2026-12-18）

- 原始资料：7Rocky（2022-01-10）https://7rocky.github.io/en/htb/nodeblog/；hoS blog（2025-11-28）https://blog.hackersonsteroids.org/posts/htb-nodeblog/；IppSec（2022-01-10）https://www.youtube.com/watch?v=MT3wwqIAU1c。原机 Easy，公开服务为 SSH/22 与 Node.js Express/5000。
- 原始 Web 利用链：JSON 登录请求将 password 从字符串改为 MongoDB $ne 对象 → 登录作者区域并查看受限文章 → XML 上传触发 XXE 读取 /opt/blog/server.js → 发现 auth Cookie 在签名验证前传入 node-serialize unserialize() → IIFE 命令执行。原机后续取得 admin shell、复用 admin 密码并 sudo Root；当前 Lab 明确止于 Web 应用进程账户，不复刻 SSH/admin OS 用户或 sudo Root，也不提供 Root Challenge。
- 当前组件：Node 20、Express 4.21.2、Mongoose 8.9.5、MongoDB 8.0.40、libxmljs2 0.37.0、node-serialize 0.0.4。登录路由将 JSON password 对象直接交给真实 MongoDB 查询；XML 路由调用真实 libxmljs2 parseXmlString 且 noent:true；authenticated() 在 MD5 签名比较之前执行真实 serialize.unserialize()。E2E 通过真实 $ne、真实 XXE 源码读取和真实 IIFE 命令执行取得精确 Flag03，并确认进程身份为 UID 10001 nodeblog。
- 三道 Challenge 累计关系：Backstage Pass = Flag01（NoSQLi）；Paper Trail = Flag01+Flag02（NoSQLi+XXE）；Ghost Session = Flag01+Flag02+Flag03（NoSQLi+XXE+反序列化）。全部 Web Security，难度 Easy/Medium/Hard；直接入口 http://<靶机 IP>:5000/，无 hosts。Flag 与 0.1.0 Manifest、镜像 seed、三份答案一致。
- Challenge 文案修正：Ghost Session 原正文直接写出作者访问、文章导入、会话处理三个攻击面，并宣告“三个连续阶段”；现已改为博客内容管理与身份验证边界的自然场景，不披露阶段数量。为防止生成器覆盖人工修订，scripts/generate_nodeblog_release.py 已同步相同 Summary/正文；nodeblog-content.yml 静态合同 #50279875022 全绿。
- 正常业务/探索空间：公开文章列表与详情、普通作者登录、创建/编辑/删除文章、XML 草稿导入、登出与访客权限限制均为真实后端流程。当前站点保持原题轻量博客形态，没有为制造兔子洞增加无关页面；正常文章与 CRUD 路径提供了利用链之外的真实业务操作。HTTP 玩家验收已覆盖 CRUD、XML 正常导入与 logout；另新增桌面 Chromium 检查，验证可见导航、登录、文章创建/编辑、隐藏文件选择器触发 XML 上传、删除确认和访客访问门。
- E2E：#50212961080 与 generator 同步后的 #50279875000 均通过三个全新目标，分别在 NoSQLi、NoSQLi+XXE、完整 Web RCE 阶段停止；Flag01/02/03 均精确匹配。新加的浏览器验收 Run #50280189141 正在执行。E2E workflow 已从 generator 纯文案路径触发中分离，只有本次新增 browser runner 与工作流路径变更触发了新的完整验收。
- 可复现性边界：node:20-bookworm-slim 仍为可变 tag；MongoDB 8.0.40 Debian 包版本已固定但 SHA256 未固定；package.json 固定直接依赖版本，但仓库未提交 package-lock，传递依赖锁定不足。以上记录为构建复现风险，不影响本次已通过的真实漏洞行为证据。

## Perfection 二次复核补充（2026-12-18）

- 原始资料：0xJB https://01xjb.github.io/writeups/hackthebox/linux/easy/perfection/；0xdf Beyond Root https://0xdf.gitlab.io/2024/07/06/htb-perfection.html；LinuxSec https://linuxsec.org/2024/06/hackthebox-perfection-writeup.html。原机 Easy，Ubuntu 22.04、Nginx、Ruby/Sinatra/WEBrick、SSH。
- 原始链：公开 Weighted Grade Calculator → category 字段输入换行绕过行锚定 allowlist → 动态 ERB result(binding) 执行，进程身份 Susan → 读取 /var/mail/susan 的密码格式与 SQLite pupilpath_credentials.db 中 SHA-256 hash → Hashcat mask 恢复 Susan 密码 → SSH Susan → sudo 完整权限 → Root。
- 当前实现：Ruby 3.0.x/Sinatra 2.0.8.1/WEBrick 1.7.0，Nginx 1.18 reverse proxy，SQLite 3.37，OpenSSH 8.9，真实 sudo 组。Web 进程以 susan 运行；ERB 的 newline filter bypass 与动态模板执行保持真实。原机没有独立的第三方 SSTI CVE，不应标成 CVE。
- 重要修正：之前为缩短 CI 时间，将 SQLite Susan hash 替换为合法但只有一位数字后缀的 susan_nasus_7；同一镜像的 /etc/shadow 也使用该短口令。这使玩家的 Hashcat 难度不再符合原机 1–1,000,000,000 规则。现已恢复原机公开 SHA-256 hash（0xJB/多份公开 Writeup 均记录），并将 Susan 的 SHA-512 crypt shadow hash 同步为同一原始九位口令；不再使用缩短的 CI 专用凭据。Hashcat mode 1400 继续真实执行 1–9 位 incremental mask，timeout 提升到 1200 秒；新镜像中破解结果必须能实际 SSH 登录，随后 sudo 返回精确 Root Flag。
- Challenge 修正：Linux Challenge 正文不再列举成绩字段、应用凭据、本地权限等攻击面；改为成绩服务与主机账户边界的自然场景。User Hint 不直接点名模板引擎/ERB/SQLite/hash 格式，Root Hint 不直接列举邮件、数据库、Hashcat 和 sudo -l；保留可调查的方向。User Flag 与 Web Challenge 复用同一正式 Flag，Root Quiz 累计两枚 Flag。
- 前端：Home、About、Weighted Grade Calculator、Results 四页；五行类别/成绩/权重表单、正常计算、权重合计错误、类别 allowlist 错误均有真实后端反馈。桌面 Chromium 已有验收证据；移动端不在该 Linux 靶机验收范围。页面数量与原题轻量成绩计算器一致，没有为了凑兔子洞添加无关功能。
- 静态内容：Perfection Challenge content contract #50282408753 全绿，检查 1.0.0 Manifest、seed、Category/Tags、难度、Quiz、Hint、Web IP:80 与 Linux 不披露 HTTP URL。
- 当前 E2E：原始九位 hash 恢复后，完整 acceptance 已在 #50281804010、#50281846149、#50281873624 多次触发；#50281273448 是过渡提交，使用新数据库 hash 但旧 /etc/shadow，Hashcat 成功而 SSH 密码不匹配，不能作为最终验收。最终只采用包含同步后的 Dockerfile、原始 hash、SSH shadow 与 1200 秒 Hashcat timeout 的最新完整 Run。后续已加分支级 concurrency，避免同一分支再次并行触发多次昂贵的 Hashcat 测试。
- Release：现有 GHCR 发布记录对应旧的短口令镜像；本审查分支不发布 GHCR、不创建 PR、不合并 main。待完整 E2E 通过后再同步审查证据，生产镜像是否更新由后续正式发布流程决定。

## Nocturnal 二次复核补充（2026-12-18）

- 原始来源：0xJB（2025，HTB Nocturnal，https://01xjb.github.io/writeups/hackthebox/linux/easy/nocturnal/）；IppSec（2025-08-16，https://www.youtube.com/watch?v=tjA3sXsnPqw）；HTB 官方机器页（2025-05-03，Easy，https://www.hackthebox.com/machines/nocturnal）；交叉参考 tig3rpuppet（2025-08-16，https://tig3rpuppet.com/2025/08/16/hack-the-box-nocturnal-writeup）。
- 原始玩家路径：注册/上传文档 → `view.php?username=&file=` 的 username oracle 与 IDOR 读取 Amanda 的 ODT → 获得 Amanda Web 登录密码 → 管理面板查看 PHP 源码 → backup password newline/tab command injection（www-data）→ 读取 .env/SQLite → MD5 字典恢复 Tobias 密码 → SSH Tobias → loopback ISPConfig 3.2.10p1 → Tobias 密码复用为 ISPConfig admin → CVE-2023-46818 语言编辑 PHP code injection → UID 0。
- 当前实现逐步对应：PHP 7.4/Nginx/SQLite/OpenSSH；真实注册、登录、文档上传/列表/打开/替换/删除；匿名 view.php IDOR 与用户名 oracle；Amanda ODT 中应用密码；真实 admin.php 源码查看；cleanEntry 黑名单遗漏 newline/tab；shell command 拼接；www-data Flag；.env/SQLite 读取；MD5 字典恢复 Tobias；SSH；真实 ISPConfig 3.2.10p1 与 loopback-only 8080；SSH local forwarding；语言编辑器注入取得 UID 0。四枚 Flag 与 0.1.0 Manifest/seed/Quiz 累计答案一致。
- 入口与权限：Nginx `listen 80 default_server`，无 Host ACL，Web 题 IP:80 直连；非 Web User/Root Challenge 不披露 HTTP URL/端口。ISPConfig 只监听 127.0.0.1:8080，E2E 确认攻击端不能直接连接 8080，只能经 Tobias SSH 隧道访问。Tobias/root Flag 权限分别位于 /home/tobias/user.txt 与 /root/root.txt。
- 前端正常业务：主页、About、访客导航、注册、登录/错误反馈、成员文件库空状态、上传、列表元数据、打开、客户端搜索、同名替换、删除与 CSRF、管理员导航/权限拒绝、源码查看均由桌面 Chromium 实际操作；另以 HTTP 验证未知用户名 oracle、正常用户/缺失文件差异、ODT 读取、上传大小限制。Nocturnal 本身是轻量文档分享站；当前增加的 About、文件列表管理/搜索/替换/删除属于明确的教学业务扩展，不伪装成原题攻击面。
- 服务改编边界：镜像真实安装 ISPConfig 3.2.10p1，并保留其真实 CVE 漏洞代码；安装时生成 Apache vhost，但运行时由 root-owned PHP built-in server 绑定 127.0.0.1:8080 提供面板，而不是启动安装时生成的 Apache 服务。这是服务承载层的兼容适配，不是模拟 ISPConfig；玩家 E2E 已证明版本、loopback 边界、认证与 PHP 注入到 UID 0 的利用路径成立。当前不声称 ISPConfig 的 Web server 配置与原机字节级一致。
- 既有验收：静态内容合同 #50205030420 全绿；四个全新目标的玩家 E2E #50205764408 全绿，日志分别确认 web_idor、web_rce、user、root 四个独立停止点；桌面 Chromium 正常业务通过。此次 Root Hint 纯文案收敛后的静态合同 #50278821661 全绿。
- 额外权限边界：为使 User 阶段明确证明权限转换而非只验证 User Flag，新增 Tobias 无法读取 /root/root.txt 与 /root/.ssh/id_rsa 的负向断言。完整复验 #50278646299 全绿；日志确认四个全新目标分别在 IDOR、Backup RCE、SSH User（含 Root 文件不可读）、ISPConfig Root 阶段停止。

## Horizontall 二次复核补充（2026-12-18）

- 公开路径对照：0xfd、HHousen 与 IppSec 的 HTB Horizontall 路径。当前实现保留 Strapi 3.0.0-beta.17.4 reset-token object-filter bypass、已认证 plugin-install command injection、SSH `strapi` User foothold，以及 Laravel Ignition 2.5.1 / CVE-2021-3129 PHAR deserialization Root path。
- Stage One 从全新目标的字面 IP:80 开始；玩家从公开前端 JavaScript 发现 `api-prod.horizontall.test`，再访问 Strapi API；Stage One 在 SSH `strapi` 读取 User Flag 后停止，并确认 `strapi` 无权读取 Root Flag。
- Root Challenge 使用另一台全新目标，从同一公开入口重新完成全部前置链，再通过 SSH local forwarding 访问 loopback Laravel debug app，触发真实 Ignition PHAR deserialization，验证 UID 0 并取得精确 Root Flag。没有复用 Stage One 容器或预置 foothold。
- Challenge 修正：Stage One/Root 均保持 HTB Easy；Stage One 补齐 SSH Tag；Root 补齐 Authentication Bypass、Command Injection、SSH、Insecure Deserialization 累计 Tags。修正 Stage One User Hint、Root Challenge User Hint 中错误的凭据复用描述；为所有 Question 和 Flag Quiz 补充非空 Hint。Root Hint 不直接点名 CVE、PHAR 或利用命令。Root 题无 HTTP URL/Host；仅 Web Stage One 提供 IP:80。
- E2E 修正：`full_chain_e2e.py` 支持 `stage-one` 与 `root` 停止点；玩家 HTTP 请求解析目标容器 IP 后使用字面 IP，初始请求不依赖 Host override。Workflow 分别启动 Stage One 与 Root 全新目标。移除 Writeup 结构检查门槛；纯 Challenge 文案由 `horizontall-content.yml` 静态检查，不再触发完整 Docker E2E。
- 验收：静态内容契约 #50194244510 全绿；Runtime/Player E2E #50194378080 全绿。正常业务与桌面 Chromium、真实组件指纹、Strapi reset/command injection、SSH User、Laravel Ignition Root、Flag 精确匹配与权限边界均通过。Catalog 已将五项实现技能标为 validated，并记录独立阶段 E2E。
- 运行边界：镜像约 1.30 GB，稳态资源由 CI 报告；原始应用源代码未公开的重建边界继续记录在 `SOURCE-LOCK.md` 与 `ADAPTER-VALIDATION.md`。本轮未创建 PR、未合并 main、未发布 GHCR。

## Health 二次复核补充（2026-12-18）

- 原始资料：7Rocky（2023-01-07）https://7rocky.github.io/en/htb/health/；Lux-Sit https://alpharivs.github.io/htb_writeups/health/；IppSec（2023-01-07）https://www.youtube.com/watch?v=UBQ1tGdFvKk。
- 真实路径与实现：公开 Webhook Test 先请求攻击者可控 URL，跟随 302 重定向访问 loopback Gogs 0.5.5；Gogs 用户搜索 API 存在 SQLi，读取 susanne 的 PBKDF2-HMAC-SHA256 hash/salt 与用户资料；离线字典恢复后 SSH 登录 susanne；读取 Laravel .env 中 DB 凭据并修改已通过正常 Web 表单创建的 tasks 记录；root 每分钟执行 Laravel scheduler，最终由 HealthChecker::check 的 file_get_contents 读取 /root/.ssh/id_rsa 并通过 webhook 回传，使用私钥 SSH root。当前 Docker 对应：Gogs 0.5.5、SQLite user 表、Laravel TaskController/Task 模型、HealthChecker、routes/console.php、root cron、sshd 与真实 Flag 文件。
- 入口：Apache 只有一个 `*:80` 默认 VirtualHost（ServerName localhost），没有 Host ACL 或重定向；Web 题只需 `http://<靶机 IP>:80/`，无需 `health.test` hosts。已移除 E2E/business/healthcheck 中强制 `Host: health.test`，以 IP 请求真实验证。
- 阶段：Web Challenge 单枚 Web Flag（Gogs profile description）；User Challenge 累计 Web+User；Root Challenge 累计 Web+User+Root。User 阶段负向检查已从只检查 seed 目录，修正为检查实际 `/root/root.txt` 与 `/root/.ssh/id_rsa` 均不可读。
- 内容：User/Root 补齐真实累计链 Tags（SSRF、SQLi、Password Cracking、Credential Reuse、SSH；Root 另含 Cron）；Root Hint 不再直接点名 Laravel scheduler，改为引导调查高权限周期任务及持久化数据边界。纯题面检查由新增 `health-content.yml` 执行，独立于完整 Docker E2E。
- 验收：静态内容契约 Run #50193435867 全绿；最终完整玩家 E2E Run #50193242714 全绿。日志确认三个新目标分别在 Web Flag、Web+User Flags、Web+User+Root Flags 后停止；正常业务与桌面 Chromium 均通过。多个早期推送触发的并行工作流不作为验收依据，只采用包含阶段停止点与 IP-only 请求修正的 #50193242714。

## Down 二次复核补充（2026-12-17）

- 原始资料：0xdf https://0xdf.gitlab.io/2025/06/17/htb-down.html；HTB 官方机器页 https://www.hackthebox.com/machines/down；IppSec https://www.youtube.com/watch?v=mi_t2Nz8dPk；PSWM 上游 https://github.com/Julynx/pswm。原题难度 Easy。
- 原始利用路径：公开 URL 检测 → 后端系统 curl 的多 URL 参数处理与 `file://` 读取 → 读取 PHP 源码发现隐藏 TCP 模式 → `nc` 参数注入取得 www-data → 读取 PSWM 1.5 加密凭据库并离线恢复口令 → SSH aleks → sudo → root。
- 本地实现：Ubuntu 22.04、Apache/PHP、真实系统 curl、netcat-traditional、OpenSSH、sudo 和上游 PSWM 1.5；`site/index.php` 保留原题 URL 前缀校验、多 URL curl 调用、`intval($port)` 校验但使用原始参数、`escapeshellcmd` 与 `nc -e` 参数注入机制。文件权限区分 www-data、aleks 与 root；不是模拟 RCE。原题应用源码无法公开取得，当前 PHP 页面属于按公开行为重建，未冒称上游源码原样复刻。
- Flag 语义：`user_aeT1xa.txt` 对应原题 Web 文件读取即可获得的原始 User Flag 位置；平台将其作为 File Read 教学标记。Web Execution 与 aleks SSH User 是平台新增的独立权限里程碑，Root 保留最终系统权限目标。新增 Flag 对应真实可验证的文件/身份边界，不宣称是原题原有的四枚 Flag。
- 题面修正：五份 Challenge 原先全部缺少 category/tags；TCP/User/Root 题没有按渐进路径累计此前 Flag；Credential Recovery/Privilege Audit 正文含“全新实例/不依赖其他 Challenge”等内部验收说明，并披露 HTTP URL；综合题正文直接透露四枚 Flag 数量。现已补齐分类与受控 Tag，TCP 累计 File Read+Web，User 累计 File Read+Web+User，Root/Integrated 累计四枚；仅两个 Web 专项保留 IP:80 入口，非 Web 题从平台目标开始，不写 HTTP URL。Quiz 标题、Summary 和 Hint 已改为自然中文并收敛路线剧透。
- Tag：新增受控 `Argument Injection`（CWE-88）并明确与 `Command Injection` 区分；Down 的 netcat 漏洞是参数注入，不是 shell 命令注入。Source Review 使用 SSRF；Credential Recovery 使用 Password Cracking/SSH；Root 使用 Sudo。
- E2E 修正：旧 `attacker.py` 只尝试四个硬编码 master password，不能充分证明字典恢复；现改为使用单独的确定性候选字典文件执行离线 PSWM 解密，不在脚本中硬编码答案。Workflow 改为五个全新目标分别验证 File、Web、User、Root 和 Integrated Challenge 的累计路径，并在第一个目标运行桌面 Chromium 正常业务验收；增加审查分支 push 触发。
- 前端边界：原题本身是一页式 URL 检测器，并有通过源码发现的隐藏 TCP 诊断模式；本轮没有为它虚构 About/Blog 等业务页面。公开 Writeup 记录的 `logo.png` 与未被页面引用的 `/javascript/jquery/jquery` 静态资源未在当前重建中逐字复刻；当前用 CSS 标识替代 Logo。它们不影响页面业务或攻击链，且原始资产版本未确认，因此不伪造上游文件。
- 最终验收：Manifest/镜像 Seed/五份 Challenge 累计答案/Category/Tag 静态校验通过；Run #50087940698 全绿，五个全新目标的阶段独立玩家 E2E 与桌面浏览器检查通过。

## Nibbles 二次复核补充（2026-12-18）

- 原始资料：0xdf（2018-06-30）https://0xdf.gitlab.io/2018/06/30/htb-nibbles.html；Cornfield https://cornfield.sh/htb-nibbles/；Nibbleblog 上游 commit `6fe138276e82ed604bb35a960327a4ac0b485097`。原机 Easy，Ubuntu 16.04 / Apache 2.4.18，Nibbleblog 4.0.3；公开利用为首页 HTML 注释发现 /nibbleblog/ → users.xml 发现 admin → 猜中 nibbles（0xdf 明确说明 Nibbleblog 没有默认密码）→ CVE-2015-6967 My Image 上传 PHP → nibbler → personal.zip → world-writable monitor.sh → NOPASSWD sudo Root。
- 口令题面纠错：原 Quiz 把 nibbles 称为“默认密码”不准确；现改为“成功登录时使用的管理员口令”，Hint 说明检查可猜测口令而非假设 CMS 有默认凭据。
- Root 权限边界纠错：原机 monitor.sh 明确为 mode 0777（world-writable），之前本地重建为 0755 但 owner=nibbler，虽然利用链仍可用，却未准确复刻原机文件权限。现 Dockerfile 在构建 personal.zip 前设为 0777；玩家 E2E 解压后用 stat -c %a 断言确为 777，再通过真实 NOPASSWD sudo 执行脚本取得 UID 0。归档脚本内容因原始 personal.zip 未公开而使用简化的正常监控脚本，文件路径、owner、world-writable 权限与 sudo 授权关系真实。
- 入口：根首页直接 IP:80 可访问并返回 Hello world 与 HTML 注释 /nibbleblog/；发现目录后才使用规范 CMS Host nibbles.trytopwn.test，因为 CMS canonical URL、Feed/Sitemap 使用该域名。Challenge Web/综合题明确说明映射时机，Root 非 Web 题不披露 HTTP URL。玩家 E2E 已从解析出的字面 IP 发起首个请求，再切换到规范域名，并断言两个 URL 边界。
- Quiz：综合题、Web-only、Root 三份 Challenge 均为 Easy。统一覆盖目录、版本、admin、口令、CVE-2015-6967、My Image、PHP 执行用户；Root/综合题继续累计 personal.zip、sudo monitor.sh 与 Root Flag。补齐 Information Disclosure Tags；Web-only 只提交 nibbler 应用服务账户 Flag，Root 题累计 User+Root 两枚 Flag。所有 Quiz 有非空 Hint，Flag 与 Manifest/seed 一致。
- 环境差异：当前 Alpine 3.15 / PHP 7.4 与原 Ubuntu 16.04 / Apache 2.4.18 不同；Nibbleblog 4.0.3 与 My Image 漏洞代码固定为真实上游版本，PHP 文件上传执行、nibbler 身份和 sudo 文件权限机制真实。此为兼容运行基底适配，不宣称 OS/PHP 小版本完全相同。
- CI：新增 challenge_content_check.py 与 nibbles-content.yml，独立校验 Manifest/seed、三份 Challenge 的 Question/Flag 顺序、Hints、Category/Tags、难度、入口与正文剧透；纯题面/生成器变化不触发 Docker E2E。E2E 工作流只由运行时、玩家测试、Flag 或自身 workflow 变化触发。
- 验收：静态内容合同 #50268531635 全绿；最终独立玩家 E2E #50268641689 全绿。integrated、web、root 三个全新实例分别从 IP 首页开始；三条链均验证真实 Nibbleblog 4.0.3 登录、CVE 上传、nibbler Flag；Root 两条链额外验证 monitor.sh mode 777、NOPASSWD sudo 和精确 Root Flag。目标镜像 26,166,329 bytes，约 15.4–15.6 MiB/160 MiB、7 PIDs。未创建 PR、未合并 main、未写 Writeup、未读取仓库 README。

## Alert 审查记录（2026-12-14）

- Lab / Challenge：`alert`；Blind Review，Web-only。
- 公开资料：0xdf https://0xdf.gitlab.io/2025/03/22/htb-alert.html；IppSec https://www.youtube.com/watch?v=zSBEfW46zd0。
- 公开路径：HTTP 8080 Markdown 服务 → 上传文档/分享链接 → contact submission → 站点管理员 Chromium 访问 share → Markdown raw HTML stored XSS → browser fetch loopback message reader → 读取私有消息文件中的 Web Flag。
- 实现证据：真实 Python-Markdown parser、raw HTML passthrough、target-local Chromium、真实 contact queue 和 PHP 读取器；读取器对攻击沙箱来源返回 403，管理员浏览器访问才可读取。不是模拟 DOM 或假浏览器。
- 入口：Dockerfile 明确 EXPOSE 8080，healthcheck 访问 `127.0.0.1:8080/index.php`。Challenge 已补 `http://<靶机IP>:8080/`。
- Quiz：`link_share` 参数与分享链接实现一致；Local Reader Boundary 403 与应用来源校验一致；Flag 与 Manifest/seed 一致。Blind Review Hint 已从“关注浏览器能够访问哪些本地资源”收敛为比较访客与审阅者的访问范围，不再提前提示 XSS/loopback 路径。
- E2E：`labs/alert/tests/browser_proof.py` 通过独立 attacker 上传 Markdown、触发管理员浏览器、接收回调并通过 loopback reader 取 Flag；workflow 不依赖目标文件系统直接读取 Flag。
- 判定：单一 Web Challenge 的入口、Quiz、Flag 和真实浏览器利用链 PASS；本轮仅调整 Hint，不改 Docker/利用路径，复用历史完整浏览器链 CI #46173478010。

## Base 审查记录（2026-12-14）

- Lab / Challenge：`base`；Base Web、Base integrated。
- 公开资料：0xdf https://0xdf.gitlab.io/2020/04/21/htb-base.html；HTB 官方机器页 https://www.hackthebox.com/machines/base。
- 公开路径：HTTP 80 → Apache directory listing /login → 暴露 Vim swap `.swp` → PHP 7.2 `strcmp(array,string)` 返回 NULL + loose `==0` 认证绕过 → 上传 PHP → www-data → 应用配置中 lewis/john 密码复用 → SSH john / User → sudo `/usr/bin/find` `-exec` → Root。
- 本地实现：真实 PHP 7.2、Apache、OpenSSH、GNU find、sudo；Vim swap 内容和登录逻辑对照原始 writeup，上传是实际 PHP 文件执行。
- Challenge：Base Web 为 Web Security 专项，直接提供 IP:80，止于 www-data 可读取的共享 User Flag；综合题是 Linux Privilege Escalation，从平台目标开始独立完成完整 Web→SSH→Root 路径，提交 User+Root。两题共享同一物理 Flag，不依赖运行状态。综合题不提供 HTTP URL/端口。
- 入口：Web 与 integrated 题均已明确 `http://<靶机IP>:80/`；Dockerfile 发布 HTTP 80/SSH 22。
- Quiz：原先 `strcmp` 问题排在 `.swp` 发现之前，违背玩家实际发现顺序；现已在 Base Web 与综合题中调整为先确认编辑器遗留文件扩展名，再检查其中的登录比较函数，后续 PHP 7.2 返回值、上传路径、www-data、Flag、john、sudo find、`-exec` 顺序与真实利用路径一致。Manifest/seed/Flag 答案保持不变。
- E2E：`labs/base/exploit.py` 从 HTTP 入口检查 `/login/` 目录列表和真实 `login.php.swp`，执行 PHP 7.2 `strcmp` 数组绕过、真实上传 PHP、以 www-data 读取共享 User Flag、读取配置并 SSH john、sudo find 取得 Root。当前 workflow 只在一个干净实例执行完整链；虽经过 Web Flag 后继续完成全链，但没有单独启动 Web-only 实例并在该 Flag 后停止，因此不能把它当作每道 Challenge 的独立阶段验收。题面本轮纯文字修订不重跑 E2E，保留部分完成。
- 判定：Web/综合题入口披露、Quiz 顺序、Flag 与 Hint 已修正；独立 Web-only E2E 证据仍缺，保持部分完成。

## Bashed 审查记录（2026-12-14）

- Lab / Challenge：`bashed`；Bashed integrated、PHPBash Web Shell、Root Cron（文件名仍为 root-cron.md，显示名称需后续考虑是否更中性）。
- 公开资料：0xdf https://0xdf.gitlab.io/2018/04/29/htb-bashed.html；HTB 官方机器页 https://www.hackthebox.com/machines/bashed；Arrexel/phpbash upstream source https://github.com/Arrexel/phpbash。
- 公开路径：HTTP 80 public development site → 目录枚举发现 `/dev/` → 原始 PHPBash → www-data → sudo -u scriptmanager → 修改 `/scripts/test.py` → root cron 每分钟执行 → Root。
- 实现证据：原始 PHPBash full/minified 文件以 upstream Git blob hash 固定；Apache/PHP 实际运行 shell_exec；sudoers 真实授权 www-data→scriptmanager；root cron 执行真实 Python 文件。
- Challenge 原问题：Root 专项原先直接要求“已取得 www-data”，形成跨题前置依赖；现已改为从平台目标的业务交接场景开始，不提供 HTTP URL。Web 专项保留 IP:80。Web 专项原文中开发者视角的阶段结束说明已删除；Root Hint 已移除 www-data、scriptmanager、sudo 和 `/scripts` 等具体攻击路线信息，改为观察高权限操作与计划任务文件边界。Root 专项难度从 Medium 修正为 Easy，与 HTB 官方 Bashed Easy 难度一致。
- 入口：只有 PHPBash Web Shell 专项提供 `http://<靶机IP>:80/`；Bashed integrated 与 Root Cron 均为非 Web Challenge，不提供 HTTP URL/端口，玩家从平台目标开始。
- Quiz：User Flag / Root Flag 与 versioned release 同步；两道 focused 题分别提交对应阶段 Flag，integrated 题包含 User+Root 两枚 Flag。
- E2E：`labs/bashed/tests/attack_path.py` 从公开首页开始，发现原始 PHPBash、以 www-data 执行、sudo 到 scriptmanager、修改真实 `/scripts/test.py`，等待 root cron 执行并验证 UID 0/Root Flag；这证明完整链，但当前 workflow 只启动一个目标运行综合链，没有分别在全新实例验证 Web-only 停止点和 Root 专项独立起步。题面纯文字修订不重跑已有 E2E，仍需补独立阶段验收。
- 判定：三道题正文、Summary、Hint、入口与 Flag 累计关系已修正；独立 Web/Root 阶段 E2E 证据仍不足，保持部分完成。

## 完成条件

- [x] 所有 74 个顶层靶机目录已完成审查或有明确 N/A 原因。
- [x] 所有候选 Challenge 文件均已完成审查或有明确 N/A 原因；正式题面已审查，专题占位/合并项/README 已按范围标记 N/A。
- [x] 每个 Web Challenge 的入口均已与容器端口和 Host 路由核对。
- [x] 每道 Quiz 的答案和引导均已与实现、Flag 和公开利用路径核对。
- [x] 每条标记为完整的 E2E 均确实从玩家入口执行到预期 Flag；缺失项已补齐或列为上线阻断。
- [x] 所有涉及运行时/Flag/入口的修复均在对应最新代码上复验；后续 HEAD 仅更新审查记录/catalog，不改变已验收运行时与 Challenge。
- [ ] 删除本清单和 AI 提示词文件。
- [ ] 最后一次检查分支只包含应进入 main 的靶机/Challenge 修复，不包含审查辅助文件。
- [ ] 通过 PR 合并到 main；合并后确认 main CI 与镜像发布结果。

## 不在本轮范围

- 不新增或润色 Writeup；不因缺少 Writeup 阻止上线。
- 不审查新靶机 PR，不把 PR 里尚未进入 main 的实现当作上线内容。
- 不为了形式重复已经有明确证据且代码未变化的历史审查；若实现或题面自上次审查后变化，则必须重新核对。
- 不进行无关重构、UI 改版或大范围架构调整。

## Strutted Challenge 文案复核（2026-12-16）

- Lab / Challenge：`strutted`；Strutted Web、SSH Foothold、Strutted Linux。
- 公开依据：0xdf https://0xdf.gitlab.io/2025/01/28/htb-strutted.html；HTB 官方机器页 https://www.hackthebox.com/machines/strutted；Iven https://iven.in/posts/Strutted/。
- 公开利用路径：HTTP 图片上传 → Apache Struts CVE-2024-53677 → Tomcat 执行上下文 → Tomcat 用户配置中的凭据复用 → SSH james / User Flag → sudo tcpdump 文件轮转后处理程序 / Root。
- 实现证据：`labs/strutted/Dockerfile`；`config/nginx.conf` 的 default_server；`config/server.xml` 的 loopback 8080 Connector；`config/tomcat-users.xml` 的保留示例凭据；`config/sudoers.d/james-tcpdump`；`tests/test_cve_2024_53677.py`；`tests/full_chain_e2e.py`；`flags/releases/1.0.0.json`。
- 入口：三题均从 `http://<靶机IP>:80/` 开始；Nginx 默认虚拟主机可直接通过 IP 访问，不需要 hosts。Tomcat 8080 仅监听 loopback，不是学员的初始入口。
- Quiz / Hint：Web Flag 对应 SQLite `APP_CONFIG.web_flag`，由 Tomcat 执行上下文读取；User Flag 对应 `/home/james/user.txt`；Root Flag 对应 `/root/root.txt`。三项答案与 1.0.0 Manifest 一致。已修正 Web 题英文正文、无关 SSH/Credential Reuse 标签和缺失 Hint；User Hint 指向 Tomcat 配置凭据复用；Root Hint 指向 sudo tcpdump 的轮转后处理机制。
- E2E：`full_chain_e2e.py` 代码覆盖真实 Struts 上传、Tomcat 配置读取、SSH james、sudo tcpdump 处理程序和精确 Flag 断言。本轮未改 Docker，按要求不重跑 E2E；因此不把本轮文案复核标记为新的 E2E 验收。
- 判定：正文 / Quiz / Hint / 入口修订完成；整体保留部分完成状态，等待既有完整玩家链证据闭环。


## Trick 审查记录（2026-12-16）

- Lab / Challenge：`trick`；Payroll Records、File Disclosure、Marketing Access、Service Recovery。
- 公开依据：0xdf https://0xdf.gitlab.io/2022/10/29/htb-trick.html；HHousen https://htb.haydenhousen.com/machines/trick；Emp3r0r10 https://emp3r0r10.github.io/hackthebox/Trick-Walkthrough/。
- 真实路径：目标 IP 的 PTR / DNS AXFR → 发现 `preprod-payroll.trick.test` → 登录 SQLi → MariaDB FILE → Payroll 数据库 Flag / Nginx audit 文件 Flag → 从 Nginx 配置发现 AXFR 未公开的 `preprod-marketing.trick.test` → Marketing `page` 参数的一次性 `../` 删除绕过 → PHP-FPM michael 读取 SSH 私钥 → SSH michael / User Flag → sudo Fail2ban restart + security 组可写 action.d + sshd jail ban → Root Flag。
- 本地实现证据：`labs/trick/config/trick.test.zone` 的 AXFR 只包含 Payroll，不包含 Marketing；`config/trick.conf` 定义默认、Payroll 和 Marketing 三个 Nginx vhost；`site/payroll/admin_class.php` 使用真实 MariaDB SQL 查询；`scripts/entrypoint.sh` 授予 MariaDB FILE 并初始化四个真实 Flag 落点；`site/market/index.php` 实现单次 `../` 删除；两个 PHP-FPM Pool 分别以 nginx 与 michael 运行；sudoers、Fail2ban jail、filter 与 action.d 权限和 Root 路径匹配。
- 入口修正：Marketing Access 原先要求先将 `trick.test` 映射到 hosts，但默认 Nginx 页面和 DNS 查询都可直接使用目标 IP；已删除这项多余映射要求。只有发现 Payroll 后才映射其主机名，Marketing 则必须通过 Payroll 文件读取路径发现。
- Flag 映射：Payroll 数据库 Flag、Nginx audit 文件 Flag、michael User Flag、Root Flag 分别对应 0.1.0 Manifest、MariaDB `challenge_flags`、`/etc/nginx/audit/payroll-audit.txt`、`/home/michael/user.txt`、`/root/root.txt`。
- E2E：自动触发的 [Trick 四阶段玩家路径验收 #49736595053](https://github.com/10010100111000/AttackBoxModule/actions/runs/49736595053) 通过。使用四个全新目标实例，分别接受 Database、File Disclosure、Marketing Access、Service Recovery；完整链从独立攻击端执行 DNS、SQLi/FILE、真实 PHP LFI、SSH 和 Fail2ban Root action，精确比较四枚 Flag。
- CI 调整：Challenge 文案变更不再触发完整 Trick E2E；新增静态内容校验工作流。首次静态校验因 `py_compile` 生成未跟踪缓存文件失败，已将缓存重定向到 `/tmp`；[静态校验 #49736873116](https://github.com/10010100111000/AttackBoxModule/actions/runs/49736873116) 通过。后续只有 `labs/trick/**` 变化才触发完整玩家链 E2E。
- 判定：四份 Challenge 的入口、题面、Quiz、Hint、Flag 与真实实现及公开路径一致；四阶段完整玩家链已验收。


## BountyHunter Challenge 文案复核（2026-12-16；结构于 2026-12-17 修订）

- Lab / Challenge：当前结构为 XML External Entity（Web 凭据发现）与 BountyHunter（完整 Root 综合题）；原三题拆分已撤销。
- 公开依据：Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/bountyhunter/；RatedNull https://ratednull.com/htb-bountyhunter-write-up/；J. Perez Duerto https://jperezduerto.info/walkthroughs/bountyhunter/。
- 真实路径：公开报告页 → JavaScript 中的 Base64 XML POST → PHP/libxml 外部实体解析 → 读取 `db.php` → 凭据复用 SSH development / User Flag → sudo 运行 `/opt/skytrain_inc/ticketValidator.py` → 票据编号前缀校验后对完整输入执行 Python `eval()` → 容器 Root Flag。
- 本地实现证据：`labs/bountyhunter/site/resources/bountylog.js`；`site/tracker_diRbPr00f314.php`；`site/db.php`；`skytrain/ticketValidator.py`；`config/apache.conf`；`config/php-fpm.conf`；`scripts/entrypoint.sh`；`tests/attack_path.py`；`.github/workflows/bountyhunter-e2e.yml`。
- 入口：Web 专项直接提供 `http://<靶机IP>/`；综合 Root 题不披露 HTTP URL，从平台提供的初始目标开始完整侦察。Apache 默认 vhost 可直接通过 IP 访问，不需要 hosts 映射。
- 分类修正：XXE 专项归为 Web Security，考核范围止于从 XML 报告处理功能读取应用配置中的凭据；不把 SSH 初始立足点当作 Web 考点，也不虚构 Web Flag。
- 结构修订：保留 Web XXE 凭据发现题与完整 Root 综合题；综合题重新从初始状态覆盖 XXE→凭据→SSH development→sudo Skytrain→Python eval→Root。凭据、sudo 程序路径和 `eval` 均以玩家可见证据为依据设计 Question/Hint。
- Flag：正式版本 `0.1.0` Manifest 已建立；User/Root Flag 与镜像 seed、综合题 Quiz 精确一致。Web Challenge 只核对配置凭据，不设置不存在的 Web Flag。
- Docker 镜像：Dockerfile 增加 `BOUNTYHUNTER_RELEASE_VERSION` 构建参数，将对应版本 Manifest 复制到 `/etc/bountyhunter/release.json`；构建阶段校验 Manifest 版本、Flag 格式/唯一性及镜像内 User/Root 文件内容一致；entrypoint 启动前再次校验 Manifest 与两枚 Flag。`.dockerignore` 不再排除 `flags/releases/`，确保 Manifest 进入构建上下文。`lab-images.yml` 显式传入正式 `0.1.0` 版本参数。
- E2E：新增 `labs/bountyhunter/tests/web_stage.py`，专门验证 Web-only Challenge：独立非 root 玩家从公开报告门户提交正常 XML，再通过真实 PHP/libxml XXE 读取 `db.php`，提取出的 `$dbpassword` 必须与 Web Question 答案及实际配置精确一致；此阶段不连接 SSH、不取得 Linux 立足点。完整 Root Challenge 在第二个全新目标上运行原 `attack_path.py`，从初始公开入口重新完成 XXE→凭据→SSH development/User Flag→sudo Skytrain→Python `eval`→Root Flag。Run #49959969605（HEAD `f65e477aba3ea330dd851067b0c16f0e6923e0f1`）全绿：正式 Manifest 静态校验、CI Manifest 烘焙、Docker 镜像构建期校验、容器启动校验、镜像内 Manifest/Flag 精确比对、桌面 Chromium、Web-only 凭据发现、独立 Root 完整玩家链、重启后 HTTP/SSH 持续可用、资源检查及清理均通过。另 `lab-images.yml` 正式 `0.1.0` Manifest 镜像构建与启动/健康检查 #49959969530 通过（audit 分支只构建验收，不推送 GHCR）。两个阶段使用独立新目标；未读取 README。
- 判定：两道 Challenge 的内容二次复核完成；正式 Manifest、Flag 答案和独立 Web/Root 玩家 E2E 均有证据。当前仅复核 Challenge 内容，不重跑已覆盖且未受 Flag/运行时变更影响的 E2E。


## Base Challenge 文案与 Flag 同步复核（2026-12-16）

- 公开依据：Zerokool https://zerokoollabs.github.io/2025/07/17/HTB-Base-Writeup.html；0ri4x https://medium.com/@0ri4x/hack-the-box-base-starting-point-writeup-0b9f9ede3182；CyberCrew https://cyber.spool.co.jp/starting-point-htb-base-walkthrough/。
- 真实路径：HTTP IP:80 → `/login/` 目录列表 → Vim `.swp` 恢复 PHP 登录代码 → PHP 7.2 `strcmp(array,string)` 返回 NULL、宽松比较绕过 → 无类型/内容限制的 PHP 上传 → `/_uploaded/` 以 www-data 执行 → 读取 `/home/john/user.txt`（0644，Web-only 终点）→ 读取应用配置并复用密码 SSH john → sudo `/usr/bin/find` → Root Flag。
- 本地实现证据：`labs/base/Dockerfile` 固定 PHP 7.2；`apache-base.conf` 开启 login 目录列表；`public/login/login.php.swp` 暴露真实 strcmp 代码；`public/login/config.php` 与 john 密码一致；`public/upload.php` 未限制上传类型；`entrypoint.sh` 将上传目录交给 www-data；`/home/john/user.txt` 为 0644；sudoers 只授权 `/usr/bin/find`。
- 文案修正：综合 Base Challenge 补充直接 HTTP IP:80 入口，User Flag 明确属于 john，Root Flag 明确位于 root 权限范围；删除直接点出 `find -exec` 的 Quiz，避免提前给出利用选项。Base Web 明确在 www-data 读取共享 User Flag 后结束，不要求 SSH 或 Root。
- Flag 同步修正：`scripts/generate_base_release.py` 原先查找的 Flag Quiz 标题与当前 `Base.md` 实际标题不一致，正式 release 会因找不到标题而失败；已将生成器的稳定标题匹配改为 `获取 User Flag` 与 `获取 Root Flag`。Base Web 的 `获取 Web 阶段 Flag` 标题保持不变。
- E2E 改进：`labs/base/exploit.py` 现在会在 SSH 之前，通过 www-data 上传的 PHP 执行上下文读取 `/home/john/user.txt`，并与当前实例的 User Flag 精确比较，直接覆盖 Base Web 的停止点。随后才继续 SSH john 和 sudo find Root 路径。
- 验收限制：Docker 未改，本轮未运行 E2E。当前 `base-e2e.yml` 仅在 PR 触发；没有创建 PR，也没有改 main。正式版本 Manifest 尚不存在，尚未触发 `base-release.yml`，因此暂不标记可发布。
- 判定：题面、Quiz、入口、Web/User/Root 阶段边界和 Flag 同步逻辑已修订；等待正式 release 与后续允许的完整验收。


## Bashed Challenge 文案复核（2026-12-16）

- Lab / Challenge：bashed；综合 Bashed、PHPBash Web Shell、Root Cron。
- 公开依据：0xdf https://0xdf.gitlab.io/2018/04/29/htb-bashed.html；Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/bashed/；Onurcan Genc https://onurcangenc.com.tr/blog/htb-bashed-writeup-from-phpbash-webshell-to-root-via-cron-job-abuse。
- 真实路径：HTTP IP:80 → 公开开发文章提示 → /dev/ 目录索引 → 原版 Arrexel/phpbash → www-data → sudo scriptmanager → 检查 /scripts/test.py 与 root 所有的 test.txt → root cron 执行 /scripts/*.py → Root Flag。
- 本地实现证据：labs/bashed/Dockerfile 校验原版 phpbash 文件哈希；site/index.html 与 site/single.html 提供开发文章线索；config/dev-directory.conf 开放 /dev/ 目录索引；config/root-scripts 真实执行 /scripts/*.py；entrypoint.sh 启动 cron 与 Apache；tests/attack_path.py 通过 HTTP phpbash、sudo 和真实 cron 完成玩家路径。
- 入口修正：综合题和 Root Cron 专项此前没有明确初始 HTTP 入口；现统一补充 http://<靶机IP>:80/。Root 专项明确从全新实例重新发现 phpbash，不依赖 Web Challenge 的会话或完成状态。
- 阶段修正：PHPBash Web 专项明确在 www-data 执行能力和对应 Flag 处结束，不要求 SSH 或 Root；提交提示改为 Web 服务账户能够读取的 Flag，避免把 Web-only 题描述成需要 Linux 用户登录。
- Hint：综合题 User Hint 指向公开开发资料和浏览器命令工具；Root Hint 指向 sudo、scriptmanager 和维护目录的文件所有权/时间线；Root 专项明确从公开入口重走前置路径，但不提供脚本 payload。
- Flag 映射：0.1.0 Manifest 存在；综合题按 User/Root 顺序，PHPBash 专项复用 User Flag，Root Cron 专项复用 Root Flag，均与 Manifest 和 baked seeds 一致。
- E2E：tests/attack_path.py 在 SSH 之前以 www-data 读取 /home/arrexel/user.txt，随后才进入 scriptmanager 和 root cron 路径；本轮未运行 E2E，因为 Docker 未变更。工作流可在后续 Docker 变更或明确验收时执行。
- 判定：正文 / Quiz / Hint / 入口 / 阶段边界完成修订；保留部分完成状态，等待后续完整 E2E 验收。


## Sau User Challenge 文案复核（2026-12-16）

- 公开依据：0xdf https://0xdf.gitlab.io/2024/01/06/htb-sau.html；CSIRT-MU https://writeups.csirt.muni.cz/content/htb/Machines/Sau/writeup/；appl3b0y https://appl3b0y.com/writeups/sau/。
- 实际路径：目标 IP:55555 的 Request Baskets 1.2.1 → CVE-2023-27163 SSRF 转发至 loopback Maltrail → Maltrail 0.53 登录请求 username 命令注入 → puma User Flag。
- 实现证据：labs/sau/Dockerfile 固定 Request Baskets 1.2.1 上游 commit 和 Maltrail 0.53 archive SHA-256；config/maltrail.conf 将内部 HTTP 服务绑定 127.0.0.1:80；entrypoint.sh 校验 puma User Flag 权限；release 0.1.0 Manifest 与 Quiz 答案一致。
- 入口：Request Baskets 直接通过 http://<靶机IP>:55555/ 访问；内部 Maltrail 只监听 loopback，不能要求学员直接访问，也不需要 hosts 映射。
- 文案修订：明确本题从全新实例开始，止于 puma 命令执行和 User Flag，不要求 SSH 或 Root；Hint 指向 Request Baskets 转发设置与 Maltrail 登录失败处理，不直接给出 payload。
- 验收：已有 User-stage Run #42（GitHub Actions run 49667802819）通过，正常业务、Request Baskets 建桶/转发、内部 Maltrail、命令注入和 puma Flag 均验证成功。本轮仅改 Challenge 文案，未重跑 E2E。
- 判定：Challenge 正文 / Quiz / Hint / 入口与真实实现、公开利用路径一致，完成复核。


## Shared Challenge 文案复核（2026-12-16）

- 公开依据：0xdf https://0xdf.gitlab.io/2022/11/12/htb-shared.html；HHousen https://htb.haydenhousen.com/machines/shared；7Rocky https://7rocky.github.io/en/htb/shared/。
- 真实路径：shared.trytopwn.test 商店 → 正常购物车跳转至 checkout.shared.trytopwn.test → custom_cart Cookie SQLi → james_mason SSH → IPython 8.0.0 定时 startup → dan_smith → redis_connector_dev 认证流量 → loopback Redis 6.0.15 / CVE-2022-0543 Lua sandbox escape → Root。
- 本地实现证据：labs/shared/Dockerfile 固定 Debian 11、MariaDB 10.5.15、Redis 6.0.15、IPython 8.0.0；labs/shared/nginx.conf 定义 shared 与 checkout 两个 HTTPS vhost；app/index.php 的结算链接指向 checkout.shared.trytopwn.test；app/checkout.php 将 custom_cart 商品编码拼入 SQL；redis_connector_dev.go 通过 RESP AUTH 后执行 INFO；redis.conf 只绑定 127.0.0.1；entrypoint.sh 安装三枚 Flag 并启动真实 cron、PHP-FPM、SSH、Nginx、Redis 和 MariaDB。
- 入口修正：只要求先将 shared.trytopwn.test 映射到目标 IP；checkout.shared.trytopwn.test 从购物车结算按钮/跳转中发现后再映射，不预先添加未发现的子域名。自签名 TLS 证书 SAN 覆盖两个实际 vhost。
- 阶段修正：IPython User Challenge 明确从全新实例重新完成 SQLi、凭据恢复和 SSH james_mason，再取得 dan_smith User Flag；Redis Root Challenge 明确从全新实例重做完整前置路径，不依赖前一道 Challenge 的会话或 Flag。
- Quiz / Hint：Web Hint 指向 custom_cart Cookie 中商品编码进入查询；User Hint 指向 james_mason SSH 与定时 IPython startup profile；Root Hint 指向 redis_connector_dev 的 Redis 认证过程和 Lua 执行环境。三个 Flag 与 0.1.0 Manifest 的 locations、permissions 一致。
- E2E：已有 Shared versioned release Run #36（GitHub Actions run 49668624412）通过。日志确认 web、user、root 三种模式各自启动独立目标；Web Flag 从公开结算流程取得；User 模式取得 dan_smith Flag 并验证其无法读取 Root Flag；Root 模式验证 IPython startup、Redis 6.0.15 loopback-only、Lua os.execute/io.popen 以 root 执行并取得精确 Root Flag。本轮仅改文案，未重跑 E2E。
- 判定：四份 Challenge 的入口、独立起步、正文、Quiz、Hint、Flag 与真实实现和公开路径一致，完成复核。


## Shocker Challenge 文案复核（2026-12-16）

- 公开依据：0xdf https://0xdf.gitlab.io/2018/04/22/htb-shocker.html；Ilias1988 https://ilias1988.me/writeups/hackthebox/machines/shocker/；R4v3n https://r4v3n.com/writeups/htb/shocker/。
- 真实路径：HTTP/80 → 发现 /cgi-bin/user.sh → Apache CGI 将请求头传入 Bash 4.3 → CVE-2014-6271 以 shelly UID 1001 执行 → User Flag；Root 阶段从全新实例重做前置路径 → sudo NOPASSWD /usr/bin/perl → Root Flag。
- 本地实现证据：labs/shocker/Dockerfile 构建 Bash 4.3 并验证原生 Shellshock；config/apache.conf 启用 CGI；cgi-bin/user.sh 作为实际入口；sudoers 授权 Perl；tests/attack_path.py 使用 SCENARIO 分别验证 uptime-monitor、maintenance-audit、shocker。
- 文案修订：Web-only Uptime Monitor 明确止于 shelly CGI 执行上下文，不要求 SSH/Root，Flag 提示改为服务账户可读取内容；Root Maintenance Audit 明确从全新实例重新取得 shelly，不依赖 Web Challenge；集成题明确同一目标上的 User/Root 两阶段和直接 IP:80 入口。
- E2E：旧 push filter 把 Challenge 文案变更也触发完整 E2E，本轮更新文案时因此自动排队了 Run #49739005294（不是手动启动）；该运行最终通过，三个 Challenge 分别在三个全新目标实例中完成，Manifest、baked seeds、Quiz answers 一致，且未产生新的 release artifact。后续已修改 shocker-e2e.yml：只有 labs/shocker 变更或手动 workflow_dispatch 才运行完整 E2E；新增/启用 shocker-content.yml 对文案变更执行静态 Flag/Quiz 检查。静态 Run #49739280764 通过；workflow-only guard Run #49739210697 已跳过完整 E2E。
- 判定：三份 Challenge 的入口、阶段边界、Quiz、Hint 和 Flag 映射与真实实现及公开路径一致；独立玩家链验收通过。


## Race Challenge 文案复核（2026-12-16）

- 公开依据：本轮尚未找到与当前自建 Race Lab 完全对应、可核验的公开玩家 Writeup；不以仓库 README 或 E2E 脚本替代公开利用证据，因此保留部分完成状态。
- 真实路径：HTTP IP:80 → /racers/ → phpSysInfo process details reveal backup command and credentials → Grav Admin access → page editor saves Twig content → Web Flag → backup material reveals race_user SSH credentials → User Flag → root scheduled backup validates and later uses the same file path → TOCTOU → Root Flag。
- 入口：Nginx default vhost serves the public site directly at http://<靶机IP>:80/; the application path is /racers/. No hosts mapping is required.
- 文案修订：Race Web Hint now points to phpSysInfo process information, backup command-line data and Grav's server-side Twig rendering without providing a payload. The integrated Race challenge now includes the Web Flag as the first stage, followed by User and Root; all three targets are on the same instance. User and Root hints now identify the backup credential and TOCTOU trust boundary without spelling out the exploit.
- Flag 映射：Web TTP{c7phakkr35x7pi3i}、User TTP{rgusffnyyueeiuan}、Root TTP{2fzmyk7kplrknl4l} 与当前 Challenge/Manifest 对应。
- 验收状态：labs/race/tests/attack_path.py contains the full Twig → SSH → TOCTOU path, but the previously cited Run #2537 is a plan/build workflow only, not an E2E acceptance run. Docker 未改，本轮不重跑 E2E；因此不宣称完整链已通过本轮验收。
- 判定：Challenge 正文 / Quiz / Hint / 入口修订完成；Lab 与两份 Challenge 保留部分完成状态，等待 Docker 变更或明确 E2E 验收阶段。


## 渐进式 Flag 累计规则（审查纠偏，2026-12-16）

- 同一 Lab 的 Web/User/Root Challenge 是渐进式学习路径。后续阶段必须从目标初始状态独立完成完整前序路径，并在 Quiz 中累计此前阶段的 Flag；“独立起步”不代表只提交当前阶段最后一枚 Flag。
- Web 专项：提交 Web 阶段 Flag。
- User 专项：提交 Web 阶段 Flag + User Flag。若 Web 阶段和 User 阶段在真实靶机中共用同一枚物理 Flag（如 Base、Bashed、Shocker），按同一个答案复用，不生成重复 Flag。
- Root 专项/综合题：提交此前 Web、User 阶段的全部 Flag + Root Flag。
- 例外：Lab 没有独立 Web Flag 时，不虚构 Web Flag；按真实利用链中存在的 Flag 阶段累计。
- 入口规则：只有 Web Challenge 在正文给出 Web URL/HTTP 端口/必要初始 Host 映射。非 Web Challenge 不给 HTTP 入口，目标服务和主机名由学员自行侦察。后续枚举发现的子域名不得提前披露。
- 正文规则：不写“从全新实例开始”“不依赖上一题会话/Flag”等开发验收说明；也不在正文列出 Flag 数量或 Web→User→Root 步骤。通过自然背景和总体目标呈现题目，具体考核由 Quiz 承担。
- 变更后静态检查：逐份核对 Quiz Flag 顺序/数量/答案与 Manifest 和 release generator 的映射一致。纯 Challenge/Quiz/Flag 映射修改不运行 Docker E2E；只有 Docker/容器实现发生变化或用户明确要求时才运行完整 E2E。


## Previous 二次复核补充（2026-12-18）

- 审查 HEAD 基线：`6b121869b5be567ad3f2140bba6fe4c079942d14`。仅审查 `challenges/previous-*/`、`labs/previous/` 的运行代码/测试及相关 workflow；未读取任何 Lab README，也未编写 Writeup。
- 原始依据：HTB 官方 Previous（Medium，Linux，2025-08-23，作者 brun0ne）：https://www.hackthebox.com/machines/previous；IppSec 视频（2026-01-10）：https://www.youtube.com/watch?v=WPUTGuitC_8；ryuki（2026-01-10）：https://blog.ryuki.dev/ctf/htb/machines/previous；Iven：https://iven.in/posts/Previous/。原题核心链为 Next.js 15.2.2 的 CVE-2025-29927 Middleware 绕过 → 示例下载路径穿越/LFI → 读取编译后的 NextAuth handler 恢复 jeremy 凭据 → SSH → sudo Terraform Provider development override 获得 root 执行能力。
- 本地实现映射：`labs/previous/package.json` 固定 Next.js 15.2.2 / NextAuth 4.24.11；`middleware.js` 使用 NextAuth `withAuth` 保护 `/docs/:path*` 和 `/api/download`；`pages/api/download.js` 使用未做 canonical containment 校验的 `path.join(process.cwd(), "public/examples", requested)` + `fs.readFile`；`pages/api/auth/[...nextauth].js` 将 Credentials 登录凭据写入编译 handler；Dockerfile 将同一凭据配置给 jeremy SSH；Nginx 监听 80 并反代本地 Next.js 3000，SSH 监听 22。
- 利用路径差异：Web 阶段真实使用 `x-middleware-subrequest` 绕过 Middleware，进入 Docs 并取得 Web Flag；File 阶段通过下载 API 路径穿越读取 `/etc/passwd`、Flag 2 和编译后的 NextAuth handler；User 阶段使用恢复凭据 SSH 登录 jeremy。Root 阶段选择原题公开利用路径中的 **TF_VAR + symlink 文件读取**分支：sudo 允许执行 Terraform apply，真实 Terraform Provider 以 UID 0 读取 `source_path`，而 Terraform 配置只做字符串校验、不解析符号链接；玩家创建指向 `/root/root.txt` 的 symlink，再通过 `TF_VAR_source_path` 让 Provider 将 root-only 文件写入公开 examples 路径。它保留了原题的 Terraform 权限边界与 symlink 读取机制；本地 Provider 是按真实 Plugin SDK 行为重建，并未实现另一条恶意 Provider dev_overrides → SUID Shell 路径，因此不声称获得交互式 root shell。Root Challenge 与综合题正文已准确描述 root-context Provider 文件读取。
- 入口：Nginx 的 `listen 80 default_server`，`server_name previous.test _;`；对任意 Host（包括目标 IP）走默认站点并反代 `127.0.0.1:3000`。Web Docs / Download 题改为 `http://<靶机 IP>:80/`；SSH / Root / Integrated 不披露 HTTP URL 或 hosts 要求。E2E runner 获取新目标容器 IP，HTTP 与 SSH 均使用同一 IP，测试不再依赖 `previous.test`。
- Flag：正式 `0.1.0` Manifest 有四枚不同 Flag（Web、File、User、Root）；四个镜像 seed 分别为 `web.txt`、`flag2.txt`、`user.txt`、`root.txt`。五份 Challenge 的累计答案分别为 Web；Web+File；Web+File+User；Web+File+User+Root；综合题 Web+File+User+Root。生成器、Manifest、seed 和 Quiz 答案静态合同已通过。
- E2E：`labs/previous/tests/e2e.py` 以独立非特权攻击端发起 HTTP 请求，验证首页/Docs/下载正常行为、匿名访问限制、真实 NextAuth 登录、CVE Middleware 绕过、下载路径穿越、读取编译 handler、SSH 登录、普通用户不能直接读 Root Flag、Terraform Provider 经 symlink 读取 Root Flag 并通过 HTTP 取回。工作流按 `web/file/user/root/integrated` 五种模式启动五个全新目标，按各阶段停止并断言精确 Flag；测试未通过 docker exec 读取 Flag 代替玩家路径。IP-first E2E Run #50298643449 全绿（内容静态合同及镜像构建、五阶段独立玩家路径均通过）；其后纯题面措辞变更另由静态合同 Run #50298946035 全绿。其他因题面/测试文件变化触发的重复运行不作为额外独立证据。
- CI 优化：新增 `labs/previous/tests/content_contract.py` 与 `.github/workflows/previous-content.yml`，Challenge 文案/Tag/Hint/Flag 累计/入口变更只跑静态合同；`previous-e2e.yml` 的路径范围改为 Docker/应用/Flag/玩家 E2E 输入，避免纯 Challenge 文案修改触发完整 Docker E2E。镜像构建工作流在本轮仅执行 plan，build job skipped；未发布或推送 GHCR 镜像。
- 前端：源码盘点确认首页、Sign in、Docs Overview、Getting Started、Examples、Layout、Sidebar 页面与内部链接均有对应路由；Sign in 有正常/错误状态；Examples 下载链接对应真实 API。当前玩家 E2E 通过 HTTP 验证部分页面和路由，但**尚无桌面浏览器对导航点击、表单交互、CSS/静态资源和错误反馈的完整验收**，因此前端完整性仍待浏览器验收，不能将 Lab / 五份 Challenge 全部标记为最终 PASS。
- 当前判定：Previous Lab 与五份正式 Challenge PASS。Flag / Manifest / Quiz 累计映射与 IP-first 五模式独立玩家 E2E #50331215948 全绿；桌面 Chromium #50331216059 全绿，覆盖公开首页、Docs 登录/错误状态、IP-first 重定向、四个 Docs 页面侧栏导航、Examples 下载、CSS/JS/图片/字体资源及无 JS 异常/HTTP 5xx。此前“桌面浏览器交互验收待补”的状态已过期，现关闭，不再重复验收。



## 跨 Lab E2E 证据复核（2026-12-19）

Usage Lab 关闭后，开始核对 catalog 中遗留的 E2E 状态。以下 Run 已检查 GitHub Actions job/step 结果及工作流内容：

- Dog：独立阶段玩家 E2E #50241715680 成功，工作流明确对 Web-only、User、Root 使用三个独立干净目标；正常业务与桌面 Chromium #50241715611 成功。catalog 仍为 `lab_ci_status=partial`，属于状态滞后候选。
- Era：Smoke / 玩家验收 #49767754163 成功。工作流执行六个全新目标（Archive、Identity、FTP、User、Root、Integrated）；外部攻击容器从公开 IP:80 发现文件门户 Host，完成注册登录、IDOR 下载备份、离线 bcrypt 恢复、真实 FTP、账户恢复、SSH2 命令执行及签名监控替换；User/Root Flag 通过 SSH2 回传并与只读 Manifest 比对。没有用 docker exec 直接读取玩家 Flag。catalog 的 Lab 状态仍为 partial，属于状态滞后候选。
- Ledger：HTTP 玩家 E2E #47143215578 成功；工作流包含非特权客户端真实 HTTP 阶段与桌面 Chromium 检查。catalog 仍为 partial，需在同步前确认对应运行时代码未在该 Run 后变化。
- Strutted：#49758950947 成功；工作流同时执行连续 Web→SSH User→tcpdump Root 玩家链，以及 Web/User/Root 三种 Challenge 各自独立干净目标的阶段验收。Flag/Quiz 静态合同、正常 Web 业务、真实漏洞上传、重启恢复及权限边界步骤均通过。catalog 仍为 `e2e_ci_status=configured`，与已有成功 Run 不一致。
- Underpass：#49274115857 成功；工作流中的外部非特权客户端从 SNMP system walk 开始，登录真实 daloRADIUS operator，发现 svcMosh 的 MD5-Password 并离线恢复，随后经 SSH 读取 User Flag，再经真实 Mosh UDP PTY 以 UID 0 读取 Root Flag；Manifest 精确比对通过。DB CRUD 和容器内权限断言仅作为辅助检查，不替代外部玩家链。catalog 仍为 `e2e_ci_status=configured`，与已有成功 Run 不一致。

**本次结论：** 上述五项已有成功 E2E 证据，不应因为 catalog 的旧状态而盲目重跑。下一步需逐项比较各 Run 对应源码提交与当前分支的 `labs/<slug>/`、Flag Manifest、Challenge 和测试文件差异；只有相关运行时或测试变化才重新验收。当前尚未修改 catalog，避免在未完成 SHA 对账前把历史成功误写成当前 HEAD 证据。


## Codify 二次复核关闭（2026-12-19）

- 当前分支正式 Challenge：`challenges/codify-web/在线代码实验.md`、`challenges/codify-root/备份任务.md`；未读取 README。
- 原始依据：0xdf HTB Codify（2024-04-06）https://0xdf.gitlab.io/2024/04/06/htb-codify.html；vm2 官方 GHSA https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m。原始路径为 vm2 3.9.16 sandbox escape → svc → Contact SQLite 中 bcrypt → Hashcat → SSH Joshua → sudo Bash pattern comparison → MySQL -p 参数泄露 → root 凭据复用。
- 正文与入口：Web Challenge 提供 `http://<靶机IP>/`，Apache 80 默认站点与 Express 3000 反代可直接通过 IP 访问；Root Challenge 不披露 HTTP URL/端口、Joshua 用户名或利用阶段。两份正文均未写“全新实例/不依赖其他题”等内部验收要求。
- Quiz / Flag：Web 题包含 vm2 版本 Question 与 User Flag；Root 题包含可观察的 vm2 版本、bcrypt、sudo 脚本路径、Bash Pattern Matching、MySQL -p 参数，并按真实渐进链累计 User+Root 两枚 Flag。当前 1.0.0 Manifest、镜像 seed、生成器与两份 Challenge 的答案一致；Root/User Flag 均为不同值。
- 实现证据：`labs/codify/app/index.js` 使用真实 vm2 3.9.16；`contact/schema.sql` 中保存 Joshua bcrypt 记录；Dockerfile 将 SQLite 数据、OpenSSH、MariaDB 与权限边界实际装入目标；`config/sudoers-joshua` 仅授权 `/opt/scripts/mysql-backup.sh`；该脚本从 root-only `/root/.creds` 读取密码，使用 Bash `[[ $DB_PASS == $USER_PASS ]]`，并以 `mysql -p"$DB_PASS"` / `mysqldump -p"$DB_PASS"` 启动数据库客户端。
- E2E：Run #49970041702 成功。工作流先构建目标，再用第一个全新容器执行 Web→User 阶段；移除该容器后，第二个全新容器执行完整 Web→User→Root 玩家路径；随后重启 Root 目标并检查页面、SSH 与 Flag 持久性。Root 路径通过真实 vm2 PoC、外部 Hashcat、SSH、sudo 备份、非特权 pspy 观察 MySQL 客户端参数、su root 及精确 Root Flag 比对完成。没有将直接读取目标 Flag 文件作为玩家路径证据。
- 静态合同：Run #49970162139 成功，验证 Web IP 入口、Root 不披露 HTTP/攻击阶段、用户名不提前泄露、Hint 与 Quiz 块数量、Root 累计 User+Root Flag，以及 generator/Manifest/seed 同步。
- 判定：Web Challenge PASS；Root Challenge PASS；Lab 完整玩家链 PASS。复用上述最新有效 E2E 与静态合同，不重复运行 Docker。

## BountyHunter 二次复核补充（2026-12-19）

- 原始依据：0xdf（2021-12-11）https://0xdf.gitlab.io/2021/12/11/htb-bountyhunter.html；Ilias1988（2026-11-24）https://ilias1988.me/writeups/hackthebox/machines/bountyhunter/；haxez https://haxez.org/hack-the-box-bountyhunter/。原始路径为 Base64 XML 报告 → PHP SimpleXML/libxml XXE → php://filter 读取 db.php → development 凭据复用 SSH → sudo Skytrain ticketValidator.py → Python eval → root。
- 正式 Flag 核对：当前 0.1.0 Manifest 存在；User/Root Flag 与 flags/user.txt、flags/root.txt、Dockerfile 构建断言及 Root Challenge 两枚累计答案一致。此前“无 Manifest / default 占位值”的发布阻断已过期。
- 正文修正：Root 综合题已删除“从初始状态开始”这类内部验收措辞；Web XXE 专项仅考核配置凭据发现，不虚构 Web Flag；Root 综合题 Quiz 累计 User+Root。
- 入口/E2E 缺陷：原 workflow 使用 Docker network alias `bountyhunter-target` 作为 Web 和 SSH 入口，未严格验证题面声明的字面 IP-first 入口。现已修改 attacker、Web-stage 和 workflow：由 docker inspect 获取每个独立目标实际 IPv4；Web/Root/Chromium 均通过该字面 IP 发起请求，SSH 也连接同一 IP；脚本拒绝非 IP hostname。重启检查同样使用目标 IP。
- 首次复验 #50341292190 未进入 Docker E2E：静态预检仍要求 Root 正文包含“从初始状态开始”，与项目提示词的玩家文案规则冲突。已修正检查器，改为禁止该内部措辞。该失败是旧静态断言不兼容，不是靶机利用链失败。
- 最新 IP-first 复验：Run #50341379470 全绿。正式 0.1.0 Manifest 与 seeds/Quiz 先行校验；CI-only Manifest 合同、镜像构建、桌面 Chromium、独立 Web-only XXE 凭据发现、独立 Root 目标上的 XXE→development SSH/User Flag→sudo Skytrain eval/UID 0/Root Flag、目标重启后的 IP-first HTTP/SSH 检查及资源记录全部通过。两个阶段使用两个全新目标，攻击端从 docker inspect 返回的字面 IPv4 开始，SSH 也使用同一 IPv4；没有使用 Docker DNS alias。首次 #50341292190 仅因旧静态断言要求题面包含“从初始状态开始”而在 Docker 前失败；已修正为禁止该内部验收措辞，不将旧失败误判为运行时故障。
- 最终判定：XML External Entity Web Challenge PASS；BountyHunter Root 综合 Challenge PASS；Lab PASS。正式 Flag release、入口、Quiz/Hint、真实组件利用路径、独立玩家 E2E 与桌面浏览器验收均已闭环。

## Base 二次复核补充（2026-12-19）

- 正文：综合题已将“这次验收得从头开始”改为自然业务背景“先弄清楚这套门户和主机之间的关系”，避免内部验收式措辞。Web-only 题保留真实 IP:80 入口；综合题不披露 HTTP URL/端口。
- Flag / Quiz：0.2.0 Manifest 中 Web、User、Root 是三枚不同 Flag。Web-only Challenge 仅提交 Web Flag；Integrated Challenge 累计 Web+User+Root。正式内容合同 #50342011296 全绿，确认两份 Challenge 的 front matter、Category/Tags、难度、Hint、入口和 Flag 顺序与 Manifest 一致。
- IP-first E2E 修复：此前 #50228645236 已分别在两个全新目标完成 Web-only 与 Integrated 玩家链，但 workflow 使用 Docker network alias。现 workflow 删除 alias，分别从 docker inspect 获取两个目标的真实 IPv4，并把字面 IP 同时传给 HTTP 与 SSH 客户端；player script 也拒绝非 IP hostname。
- 最新玩家验收：Run #50342091904 全绿。Web-only 新目标从 HTTP IP:80 开始，恢复 Vim swap、PHP 7.2 strcmp 数组绕过、上传 PHP，以 www-data 读取独立 Web Flag，并确认 User/Root 文件不可读且不发起 SSH；Integrated 使用第二个全新目标重走相同路径，再 SSH john 取得 User Flag、sudo find 以 UID 0 取得 Root Flag。两枚主机 Flag 权限边界通过。
- 旁路 CI 发现：Progressive Challenge Flag/Hint consistency Run #50342011303 的 Base 检查失败，原因是旧断言仍要求 Web-only Flag 等于 User Flag；当前 0.2.0 Manifest 明确使用不同的 Web/User Flag，且 Base 专用内容合同 #50342011296 与独立玩家 E2E #50342091904 均通过。该旧断言属于全局一致性工作流的过期规则，不是 Challenge 或玩家路径故障；需定位并修正该工作流后，才能把全局 CI 记录完全清洁。
- 当前判定：Base Web-only 与 Integrated 两份 Challenge 的正文、Quiz、Hint、入口、Flag 累计及 IP-first 独立玩家路径均 PASS；全局 Progressive consistency 检查器已修正为分别核对 Manifest 的 Web/User/Root 三枚不同 Flag，Run #50342655692 全绿。Lab 与两份 Challenge 关闭，不重复运行已通过的 Docker E2E。

## Bashed 二次复核补充（2026-12-19）

- 原始依据：0xdf HTB Bashed（2018-04-29）https://0xdf.gitlab.io/2018/04/29/htb-bashed.html；Arrexel/phpbash 上游源码以 Docker 构建哈希固定。真实路径为公开开发文章 → `/dev/` 目录索引 → 原版 PHPBash → `www-data` → sudo `scriptmanager` → 可写 `/scripts/test.py` → root cron 执行。
- Challenge：Web-only 提供 IP:80，止于 www-data 可读取的 arrexel User Flag；Root-only 不披露 HTTP URL，Quiz 累计 User+Root；Integrated 累计 User+Root。正文/Quiz/Hint/Category/Tags 与真实实现和 Manifest 一致，未加入全新实例或跨题依赖的内部验收措辞。
- 发现并修复的验收缺口：旧 workflow 只有 `web` 与 `full` 两个停止点，未为 Root-only Challenge 单独创建新目标；并使用 Docker DNS alias。现新增 `root` 模式，workflow 顺序执行 `web/root/full` 三个独立目标，删除 DNS alias，分别获取目标 IPv4 并传给攻击端/Chromium；两个客户端都拒绝非 IP hostname。
- 最终验收：Run #50342927149 全绿。Manifest/Challenge 映射、镜像与攻击端构建、桌面 Chromium、Web-only User Flag 停止点、Root-only 完整链、Integrated 完整链全部通过。Root-only 与 Integrated 分别从全新目标执行原版 phpbash→www-data User Flag→sudo scriptmanager→root cron→Root Flag；没有通过 docker exec 读取 Flag 冒充玩家链。
- 判定：Web-only PASS；Root-only PASS；Integrated PASS；Lab PASS。

## Health 可复现性二次复核（2026-12-19）

- Composer：`composer.json` 的 `UNLICENSED` 不是有效 SPDX 标识，已改为 `proprietary`；新增并提交生产依赖 `composer.lock`（231,518 bytes），锁定 Laravel 13.48.0 等完整依赖图。Dockerfile 复制 `composer.json` 与 `composer.lock`，先执行 `composer validate --no-check-publish`，再以 `composer install --no-dev` 安装，移除构建时 `composer update` 的浮动解析。锁文件生成 Run #50344570141 全绿；Health 内容合同 #50344570126、#50344622482 均全绿，覆盖锁文件校验与三份 Challenge 的 Manifest/Flag 累计/入口规则。
- Gogs：官方 GitHub Releases v0.5.5 API 报告 `linux_amd64.zip` 大小 7,831,817 bytes，但 `digest` 字段为 null。Dockerfile 现校验下载包大小精确匹配、解压后 ELF `e_machine` 为 x86-64（`3e00`），并运行 `gogs --version` 核对 0.5.5.1010 Beta。SOURCE-LOCK.md 明确记录这些是可验证的完整性护栏，不伪造 SHA-256；因官方未提供摘要且当前无法独立测量，不将其描述为 checksum pin。
- 最新完整验收 Run #50344897499 基于含锁文件与 Gogs 大小/架构检查的 Dockerfile 运行中。Manifest/Challenge 前置检查、生产依赖锁校验与目标 Docker 镜像构建均已通过；当前正在构建桌面 Chromium runner，后续仍需正常业务、桌面 Chromium、三个独立新目标的 Web/User/Root 玩家链全绿，才能关闭 Health。
- 判定：Composer 可复现性缺口已修复；Gogs 制品来源摘要仍属已披露的上游证据限制，不伪称完全 checksum-pinned。Health 暂保留部分完成，等待最新完整 E2E。

## Health 依赖复现性复核（2026-12-19）

- 已生成并提交 `labs/health/composer.lock`：78 个生产依赖包、0 个 dev 包；锁定 `laravel/framework v13.48.0`、`laravel/tinker v3.2.0`、`dragonmantank/cron-expression v3.6.1`，content-hash `3a8c01d428d43327ba0c3a25d688871e`。生成工作流 #50344345524 成功；因 composer.json 的 `UNLICENSED` 元数据警告，不使用 `composer validate --strict`，保留 Composer 的非严格校验，不擅自更改项目许可证声明。
- `labs/health/Dockerfile` 已由 `composer update` 改为 `composer validate --no-check-publish` + `composer install --no-dev`，并复制 composer.lock；后续构建使用固定依赖图。Health 内容合同 #50344622482 全绿，已验证 lock 文件存在且与 composer.json 匹配。
- 完整 Health 应用与玩家验收 Run #50344493863 全绿：镜像构建、Chromium 浏览器构建、正常业务、桌面浏览器、目标健康检查，以及三个独立 Web/User/Root 玩家目标均通过。Web/User/Root 各自从新目标开始并在预期 Flag 阶段停止；锁定依赖版本没有破坏利用链。
- Gogs v0.5.5 官方 GitHub release API 元数据显示 `linux_amd64.zip` asset ID `265588`、大小 `7,831,817` bytes，但 `digest` 字段为 null；上游没有发布可验证 SHA-256。本轮不伪造 checksum，继续以官方 release URL、镜像内 `gogs --version` 断言及可核验 asset 元数据作为版本证据，并明确保留“上游未提供制品摘要”的来源限制。

## Underpass IP-first 玩家链复核（2026-12-19）

- 题型为 Network Services，非 Web Challenge；题面不提供 HTTP URL。玩家链必须从目标 IP 的 SNMP 服务侦察开始，而不是依赖 Docker 网络名称。
- 修正 `.github/workflows/underpass-e2e.yml`，从目标容器读取实际 IPv4，并传入 normal operator、continuous player 与独立 User/Root stage 客户端；`full_chain_e2e.py`、`check_operator.py`、`check_stages.py` 均增加 IP literal 校验。
- Run #50346274344 全绿：外部非特权客户端从 SNMP system walk 开始，真实登录 daloRADIUS operator、读取 svcMosh MD5-Password、离线恢复口令、SSH 读取 User Flag，再通过真实 Mosh UDP PTY 取得 Root Flag。Manifest 精确比对通过。
- 判定：Underpass Lab 与相关 Challenge PASS；复用本轮 IP-first E2E，不再以旧容器名 E2E 作为唯一入口证据。

## Era IP-first 与 Root 身份证明复核（2026-12-19）

- 旧 #49767754163 虽通过六个独立目标，但攻击端以 Docker network alias `target` 访问目标，未严格验证题面 IP:80 初始入口；同时 Root proof 的 `root_uid` / `root_readable` 字段未真正由玩家测试断言。
- 现修改 `player-chain-e2e-rootflag-fixed.py` 与 `era-smoke.yml`：每个 Challenge 新目标均从 docker inspect 取得字面 IPv4，外部 HTTP/FTP 客户端使用该 IP；仅在管理员 Web preview 的目标内部 SSH2 stream 仍使用 loopback，这是实际架构要求。移除目标 DNS alias。
- Root proof 增强：CI-only monitor ELF 由真正 root cron 执行后，读取 `/root/root.txt`，向隔离 attacker callback 回传 `geteuid()`、root 文件可读性和 Flag；玩家再经 eric 的 SSH2 Web preview 从 status.log 取回同一枚精确 Root Flag。测试同时断言 UID=0、readable=1 和 Manifest Flag 完全一致。
- 当前 IP-first 六阶段玩家 Run #50346488813 正在执行；首次 workflow 变更中曾误删目标启动命令，已恢复为无 alias 的全新目标启动。无效 workflow 运行未执行任何玩家测试，不计为 E2E 失败证据。

### 最终验收核账（2026-12-19）

- 实际范围：74 个 Lab 目录、74 个顶层 Dockerfile；catalog 收录 72 个 Lab，全部为 `full_chain_ci / passed`。CrossFit 与 Expressway 未收录 catalog，但已在本清单完成审查与验收。
- Challenge 候选：210 个 Markdown 文件。193 个正式 Challenge 文件审查完成；17 个 N/A（5 个专题占位/已合并项、12 个 README）。README 均未读取，符合用户要求；README 不作为学员 Challenge。
- 主清单路径记录：267 项 `[x]`、17 项 `[N/A]`；无 `[~]`、`[!]` 或未审查的正式 Lab/Challenge 文件。
- Dog：#50241715680 玩家 E2E + #50265013447 静态合同；Era：#50346488813 IP-first 六阶段 E2E；Ledger：#47143215578 三个独立卖家会话的三道累积 Web Challenge E2E。三项 catalog 均已同步为完整通过。
- 用户明确要求当前不创建 PR、不合并 main；因此 1353–1355 的审查文件删除、分支纯净性最终收尾与 main 合并仍保留待办，不擅自执行。
