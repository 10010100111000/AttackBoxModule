# Shocker 单台复审

## 范围与选择

原始审查基线 601ddba0e7a69784c0f86da459db5e550449ca1a；交付基线 8a662719f2c214c51771c5ef36b3784f4c964cbc。首次实际实现提交 034a49ca5f5a3fea8fb439891dfe3bff42c35d32（2026-11-21 22:02:23 UTC）。Funnel 已合并；Devvortex 已有独立未合并 PR #273，本轮不覆盖。Shocker 是下一台尚未开始单台复审的早期 Lab。保留三个 Challenge slug、两枚 0.1.0 Flag 与既有目标范围。

## 证据与参考

- 当前 Dockerfile 固定官方 GNU Bash 4.3 源码归档并验证 SHA-256，原生 Apache mod_cgi 通过 CGI 配置调用 user.sh；正常脚本返回固定开头及动态 uptime。Apache 运行账户 shelly UID 1001；SSH TCP 2222 关闭密码认证；sudoers 的授权与 Flag 文件权限来自实际构建和启动文件。
- [历史 E2E #46171387248](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248) 已核对 Job 结论 success，catalog 指向 f6b3d0eb94a8aa956121ed75cbbf14acbab3bce3。测试源码包含普通页面、真实 CGI、实际执行身份、两枚 Flag 及 sudo 授权断言；该测试为一条连续路径，不能据此声称三道 Challenge 分别在独立实例上重新执行。
- 原题参考：[0xdf, HTB: Shocker（2021-05-25）](https://0xdf.gitlab.io/2021/05/25/htb-shocker.html)。参考其公开观察；当前目标为 Alpine 容器和独立重建首页，SSH 端口及其他细节以当前源码为准，不照搬原题输出。
- 权威技术参考：[RFC 3875 §4.1.18](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)、[NVD CVE-2014-6271](https://nvd.nist.gov/vuln/detail/CVE-2014-6271)、[sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html)。

## 内容修订

- 补齐 category/tags，采用 Command Injection 与 Sudo；两份专项正文改用不直接公布漏洞名称的显示文件名，保留原 Challenge slug。
- 三道题从初始靶机开始，修正原 sudo 专项的已有权限前提；不公布侦察结果和精确入口。新 Question 答案为实际 HTTP 端口、脚本文件名、真实执行身份或 sudo 输出字段；全部可从现有服务和历史测试所核对的行为发现。保留既有 Flag Quiz 的 title 及答案以避免破坏阶段匹配；原 Perl Maintenance 阶段标题仍含解释器名称，若确认没有既有学习进度，可另行改为中性名称。
- 新增两份独立中文教学说明并润色综合题解，说明 CGI 元变量、Bash 解析缺陷及 sudoers 参数授权；普通 HTTP 观察与权限概念基于真实源码。未补入完整的操作型漏洞利用请求、提权 Payload 或新一轮真实终端输出，因此完整可操作的教学解答和人工验收仍未闭环，不以文件存在代替完整验收。
- README 只保留运行和维护信息。研究证据保留于本报告。
- 生成器和既有 E2E 的 Flag 一致性步骤按显式 kind: flag 选择答案，避免误更新 Question；新增只读 --check 和合成元数据回归测试，扫描所有 Challenge 正文的 lab 绑定。新增静态工作流，不修改目标运行逻辑或已有 Flag。

## 验证边界

不修改 Dockerfile、服务、运行依赖、权限、初始化数据、发布 Manifest 或既有 E2E 攻击脚本。按复审规则，本次不主动执行新的完整玩家 E2E；保留上述历史证据，CI 状态须以当前提交实际运行结果为准。人工验收仍为 not_reviewed。旧显示名称变更保持 slug 与 Flag Quiz title；实际后台是否已经覆盖分类/标签或记录阶段进度无法由仓库确认。未完成事项：实际平台同步检查、完整操作型题解以及新提交的 CI 结果确认。

## 交付收尾

- 对照新 main 的文件树确认原始修改仅涉及 Shocker，独立应用到新基线，保留其他会话新增的教材文件。
- 只读检查保留实际 0.1.0 Manifest；合成数据测试额外覆盖 --check 对文件零写入、同版本两次生成的幂等性、普通 Question 文本不变及种子不一致时失败。E2E 保留手动入口，PR 自动触发范围收窄到目标运行文件和测试脚本，文档和生成器修订使用独立静态检查，不重复执行完整玩家路径。
- 核对 RFC 3875、NVD 与 sudoers 手册的相关技术定义。原题链接保留作内部参考，未将外部原题行为直接当作当前镜像的验证证据。

## PR 实际验证与教学复核

- 提交 2f5b47f2b0d26dd055a2d837b045a978124cd5fc 的 [PR 内容一致性 CI #48914708697](https://github.com/10010100111000/AttackBoxModule/actions/runs/48914708697) 和 [工程构建 CI #48914708674](https://github.com/10010100111000/AttackBoxModule/actions/runs/48914708674) 均已结束且为 success；构建 Job 确认实际镜像构建、启动和健康检查成功，发布步骤 skipped。此前 [push 静态 CI #48914685820](https://github.com/10010100111000/AttackBoxModule/actions/runs/48914685820) 亦成功。
- 复核 IETF Datatracker 的 RFC 3875 §4.1.18、Red Hat CVE-2014-6271 公告和 sudoers(5) 参数与认证标签定义。修正三份玩家题解中的命令占位写法，区分普通 HTTP 请求、CGI 执行上下文及 SSH 会话，补充函数导入的本地良性例子、实际固定业务响应、账户身份与目标权限边界。玩家题解不再混入 CI、历史验收或内部报告的叙述。
- 既有网络 E2E 的实现证据仍位于 labs/shocker/tests/attack_path.py；保留原测试、运行配置、Flag 与 Manifest，不增加攻击脚本、利用 Payload 或运行后门。当前完整操作型利用与提权步骤仍未写入玩家题解，不把教学原理补充描述成已经完整交付该类 Writeup。平台人工验收仍未执行。
- 本次同步 main 至 f93bfc44ef6c623283ab6092ceb0deadc52b4443，新增教材文件全部保留，Shocker 文件无交叉修改。之前的 CI 结果只对应上述提交；新提交需由实际内容检查确认。完整 E2E 未执行（本次未修改核心实现）。

## 独立累积题解（用户确认）

- 用户明确允许后续目标的题解复用并叠加必要的前置内容。三个 Challenge 仍各有自己的完整文档，不以其他 Challenge 的完成记录、Shell、会话或 Flag 为前提。
- Uptime Monitor 覆盖初始服务调查、维护脚本正常行为、CGI 元变量与 Bash 机制、身份验证及 User Flag 目标；Maintenance Audit 在自身文档内保留同一前置知识与调查过程，再讲解 sudo 授权和 Root Flag 目标，不要求提交 User Flag；Shocker 在自身文档内覆盖两个 Flag 目标。
- 统一 TARGET_IP 设置和目标网络范围，补充初始服务扫描、未链接资源调查与固定响应说明。只引用当前实现可核实的字段，不伪造完整扫描结果、Flag 或终端输出。
- 2c59721036469709ddd7a919e4002255c4eec369 的 [PR 内容检查 #48917377174](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917377174)、[工程工作流 #48917377172](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917377172) 和 [push 内容检查 #48917371248](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917371248) 均为 success。本次仅修改三个 Writeup 和本报告，没有修改题面、Quiz、Flag、生成器、运行服务或测试代码。
- 本次消除跨题前置依赖并统一累计讲解范围，但未将现有漏洞利用和提权测试的操作型 Payload 改写进玩家文档；因此仍未达到完整可执行题解验收标准，保留 Draft 和人工未验收状态。完整 E2E 未执行（本次未修改核心实现）。

## 累积题解与历史证据复核

- 3b2e3fdf667548708c95202c8c508c1f90eefd00 对应的 [push 内容检查 #48917767224](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917767224)、[PR 内容检查 #48917774180](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917774180)、[工程工作流 #48917774220](https://github.com/10010100111000/AttackBoxModule/actions/runs/48917774220) 均为 success；工程 Job 的实际构建和启动健康检查均通过，发布步骤 skipped。
- 重新读取历史 [E2E #46171387248 的 Job 日志](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248/job/141060364214)，核实五项真实网络断言：正常业务及 CGI、真实执行身份、精确 User Flag、真实 sudo 授权、精确 Root Flag。历史镜像大小 17,181,401 bytes；当次内存 3.699 MiB / 96 MiB，7 个进程。这些仅为历史测量结果，不是当前提交的运行数据。
- 本轮题解明确区分正常响应、解释器边界、身份、管理授权列表和最终文件访问验证；避免把 HTTP 500、沙箱身份、已有 SSH 会话或管理者直接读取文件误当成玩家完成目标。三个 Writeup 均保留必要前置内容，Root 专项不要求提交 User Flag，综合题在自身文档内承接两个目标。
- 本轮未重写现有操作型利用请求或提权 Payload；完整可操作步骤仍需补齐，历史 E2E 不替代三道 Challenge 的逐项人工验收。核心实现、题面、Quiz、Flag、发布数据及既有测试保持不变，未执行新的完整 E2E。

## 公开题解参考与交付范围（用户确认）

- 用户确认已有公开 Writeup 可以作为题解依据，无需重复研究或将新实测作为仅文档复审的阻塞项。本次参考 [Hackethical 的 Shocker Writeup](https://writeups.hackethical.be/writeups/shocker/)（2025-11-21 发布；搜索索引和正文缓存的更新日期不一致，不断言绝对最新）及 [D23R 的 Shocker Walkthrough](https://dua2z3rr.github.io/posts/Shocker-Walkthrough/)（2025-10-22 发布）。两份资料的主路径均为 CGI 发现、Shellshock、shelly、sudo Perl 与 root 验证。来源记录在内部报告，并按用户本轮允许公开题解参考的要求，在三个 Writeup 末尾增加独立博客的参考链接和对应阅读范围；不加入原平台域名、原题地址、旧版本终端输出或 Flag。
- 当前 TTP 环境与原题存在区别：Alpine、独立构建的 Bash 4.3、UID 1001，以及现有 E2E 采用直接 HTTP 请求验证身份和 Flag，不依赖反向连接。现有 [attack_path.py](../../labs/shocker/tests/attack_path.py) 和历史成功 [E2E #46171387248](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248) 是本环境的操作型实现参考。三份玩家题解按实际路径解释目标与结果，没有新增利用脚本或修改测试。
- 提交 1f3ef3aa479b467f0b0e46a2b79a071d514c6013 的 [push 内容检查 #48919622063](https://github.com/10010100111000/AttackBoxModule/actions/runs/48919622063)、[PR 内容检查 #48919627650](https://github.com/10010100111000/AttackBoxModule/actions/runs/48919627650) 和 [工程工作流 #48919627813](https://github.com/10010100111000/AttackBoxModule/actions/runs/48919627813) 均已完成且为 success。
- 依用户确认，公开操作型参考与既有网络 E2E 可作为详细操作的参考，不要求重新制作一套利用程序或重跑 E2E。独立题解的正文已按目标整理，具体操作以文末公开题解和仓库现有测试为参考，不重复复制全部利用请求；本次按用户接受公开操作参考的范围完成文档交付，不将重复编写利用示例作为复审阻塞项。人工验收状态保持 not_reviewed。此次仅修改三份 Writeup 与内部记录。


## 三份 Challenge Writeup 纠正

用户指出原三份 Writeup 只讲原理、没有给出真实操作过程。复核后确认该问题属实。本轮以当前镜像及 labs/shocker/tests/attack_path.py 为事实依据，重新编写三份玩家文档：
- Uptime Monitor：从端口扫描、目录与脚本枚举、普通 CGI 请求开始，给出 Shellshock HTTP Header 请求和 User Flag 读取。
- Maintenance Audit：包含相同的初始侦察与 CGI 利用，然后通过同一 HTTP 执行通道运行 sudo -n -l，再由 sudo Perl 读取 Root Flag；不要求先完成其他 Challenge。
- Shocker：在单份文档中完整展示 User 与 Root 两个目标。
- 本环境的利用路径是单次 HTTP 请求触发 CGI 命令执行；没有要求玩家建立反向 Shell。命令与输出只使用当前测试已覆盖的执行身份、sudo 规则和 Flag 路径。Flag 值使用占位符。
- 公开参考：dua2z3rr, Shocker Walkthrough - Shellshock Vulnerability & Perl Sudo Exploitation（2025-10-22 发布，2026-09-01 更新）；Strikoder, Shocker writeup & walkthrough。两者的原题路径用于参考，当前靶机具体路径按本仓库 E2E 校正。
- 本次只修改三份 challenges/.../writeup.md 和本报告；不修改靶机、Flag、Challenge Quiz、镜像或 E2E。现有历史完整 E2E #46171387248 曾成功验证 HTTP CGI、shelly 身份、User Flag、sudo Perl 授权和 Root Flag。本轮未重跑 E2E。
