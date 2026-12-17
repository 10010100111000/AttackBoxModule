# AI 执行提示词：main 靶机与 Challenge 上线质量审查

你正在审查仓库 `10010100111000/AttackBoxModule` 的 main 快照，工作分支为 `audit/main-labs-challenge-quality-20261214`。

## 唯一目标

尽快让 main 中已经制作完成的靶机和 Challenge 达到可上线质量。审查重点不是代码风格、PR 清理或 Writeup，而是：

1. Challenge 正文是否与靶机真实实现脱节。
2. Quiz 的问题、答案、Hint 是否正确、可观察、有效引导学员完成任务。
3. Web Challenge 给出的访问入口（协议、IP/域名、端口、路径、Host/hosts 要求）是否能真实访问。
4. 结合原始靶机公开 Writeup，判断当前 Docker 实现是否真的支持该利用路径。
5. 靶机 E2E 是否从玩家入口执行完整利用流程，并逐阶段正确取得 Flag。

## 必须遵守

- 只审查本分支所基于的 main 中已经存在的靶机和 Challenge。不要把打开的 PR 或未合并分支内容带入审查。
- 不新增、不润色、不维护 Writeup。仓库中现有 Writeup 只可作为线索；外部公开 Writeup 用作核验依据。
- 不把镜像构建、容器健康检查、内部文件检查、直接读 Flag、数据库直改或调用内部函数算作完整玩家路径 E2E。
- 必须回溯审查此前已经标记为 PASS/已完成的全部 Challenge，不能只检查本轮新处理的靶机。特别复核所有正文中出现的域名、hosts、IP、端口和路径要求，查明是否真的由 Docker 中的 Nginx/Apache/应用 Host 路由或平台网络设计所必需；历史 E2E 通过不代表入口文案合理。
- **只有 Web Challenge 才在正文给出 Web URL、HTTP 端口或初始 Host/hosts 映射。** User、Root、Linux Fundamentals、Linux Privilege Escalation 等非 Web Challenge，即使真实利用链会经过 Web 应用，也不得把 HTTP URL/端口/域名作为初始入口交给学员；从平台提供的目标开始自行侦察。不要在正文写“从全新实例开始”“不依赖上一题会话/Flag”等开发验收说明，这些是内部验收条件，不是玩家任务文案。
- Web Challenge 必须给出学员能够直接开始的真实入口，但默认优先使用靶机 IP + 实际端口 + 必要路径；不要为了形式统一而强制配置域名/hosts。只有在初始 HTTP 请求确实依赖 Host（例如默认 VHost 不可用、Host ACL/重定向或应用路由强制指定域名）时，才在正文给出必须映射的初始域名。若 IP:port 可以访问初始站点，而其他虚拟主机需要通过枚举发现，则只给 IP:port；不要提前写出待发现的域名，也不要要求学员预先映射。后续发现的虚拟主机由学员按实际需要自行解析或映射，不必在题面预先列出。必须检查 Nginx/Apache/应用 server_name、Host header、监听地址、Docker EXPOSE/端口发布和真实 HTTP 请求，确认入口而不是猜测。
- 不把原始公开 Writeup 的细节盲目照抄。先确定公开 Writeup 对应的原始产品/版本，再检查本仓库复刻的真实组件、版本、配置、数据库和文件是否支持同一条路径。明确标注“忠实复现”“改编路径”或“当前实现不支持”。
- 不猜答案。Flag 必须从 Manifest、容器初始化、应用/数据库存储和真实玩家利用路径交叉验证。
- 每道 Challenge 独立判断。不能因同一靶机某一道 E2E 通过，就推断其他 Challenge 通过。
- 不重复做无意义的历史审查。先比较该 Challenge 文件/实现与上次审查证据；只有正文、front matter、Quiz、Hint、入口、Flag、依赖或相关测试变化时才重新验证。历史 E2E 已有当前实现对应的绿色玩家链证据时，题面纯文字修订不要求无意义地重跑完整 E2E；若修订改变了入口、Host/端口、Flag、利用路径或实现，则必须针对性复验。
- 不对 main 直接提交。所有修复都在 `audit/main-labs-challenge-quality-20261214` 完成，按小范围提交，并在修复后运行针对性和相关完整 E2E。
- 不擅自关闭 PR、合并 PR、改动新靶机 PR 或发布镜像。
- 不做无关重构；上线优先，修复应最小化。

## 工作顺序

### A. 建立事实基线
1. 读取本分支 HEAD、main 基线、完整 labs 树、顶层 Dockerfile、Challenge 文件和现有 E2E/workflow。
2. 读取 `docs/AI_MAIN_LAB_RELEASE_AUDIT_CHECKLIST.md`，逐项更新状态。
3. 将 Challenge front matter 中的 `lab:` 映射到真实 `labs/<slug>/`。识别错映射、孤儿 Challenge、没有 Challenge 的靶机、重复/综合题和多阶段关系。
4. 审查对象仅限 `challenges/` 下正式 Challenge 文件及其 front matter、正文、Quiz、Hint。不要读取 README.md、README 或其他 Lab 说明文档，也不要用它们代替 Challenge 正文。明确命名为 `writeup.md` 的文件不作为审查对象；公开外部 Writeup 仅用于核验。

### B. 每道 Challenge 交叉审查
对每道 Challenge：
1. 读完整正文、全部 Quiz 块、Hint、front matter、Flag 答案。
2. 读对应 Dockerfile、entrypoint、supervisor/systemd 配置、Web server 配置、应用源码、种子数据库、Flag Manifest/generator、healthcheck 和测试。
3. 搜索原始靶机名称 + 关键组件/漏洞 + “writeup”/“walkthrough”，优先原作者公开 Writeup、HTB/OffSec/VulnHub 官方资料、可信安全研究者；必要时多来源交叉验证。记录 URL、作者、原始机器版本/发布日期。不要只看题面推导 Quiz。
4. 按公开 Writeup 的实际利用顺序逐步映射到本仓库实现：每一步指出对应代码/配置/服务/数据证据；若公开路径与本地改编不同，明确差异及其可行性。
5. 核对 Flag 是否位于预期权限边界、是否能按题目路径取得、答案是否一致；额外检查是否存在绕过路径（公开静态文件、前端 bundle、日志、备份、数据库、镜像层、可匿名读取路径）。
6. 核对 Web 入口：正文写明的 scheme、IP/hostname、port、path 与 Docker EXPOSE/ports、监听地址、反向代理 upstream、server_name/Host 判断逐一对应。用真实 HTTP 请求验证，不以 README 或 CI 的静态断言替代。
7. 审查 Challenge 的阶段表达与教学引导：Web/User/Root 的正文是否符合该阶段的学习目标；题面是否错误要求“先完成上一题”、是否重复或错配 Flag；Quiz 问题是否有意义、答案是否正确且能从真实靶机路径中获得、Hint 是否指向真实线索并形成有效引导。**渐进式 Flag 必须累计：User 阶段的 Quiz 应包含该真实路径中此前 Web 阶段的 Flag 和 User Flag；Root 阶段应包含此前 Web、User 阶段及 Root Flag。若两个阶段实际共用同一枚物理 Flag，则按同一答案复用，不得伪造第二枚 Flag。独立起步不等于只提交本阶段最后一枚 Flag。** 这里审查的是正文、Quiz、Hint 的编写合理性，不把运行时独立起步作为文案判定标准。题目所描述的 Web/User/Root 利用路径是否能从新实例真实完成，必须放在 E2E 中验证。
8. 检查 Quiz：
   - 问题是否对应真实可完成的任务；
   - kind 是否正确（flag/question 等）；
   - answer 是否与该题目标阶段 Flag 或正确事实一致；
   - 答案是否能从当前目标中找到；
   - 是否错误使用管理员/root 等身份称谓；
   - 是否暗示不存在的服务、文件、账户、目录、漏洞；
   - 是否把侦察要求错误加给明确直接 HTTP 入口的 Web 题；
   - Hint 是否指出真实可观察线索、不过度泄露，也不引向错误方向。
9. 给出每道题 PASS / FIX / BLOCK / N/A，并记录证据和修复建议。

### C. E2E 审查（最重要）
1. 阅读测试代码，不只看 CI 绿灯。
2. 对照公开 Writeup 和真实靶机实现，写出玩家路径阶段图。
3. 确认 E2E 从公开入口开始；真实执行 Web 请求、认证、利用、横向/本地枚举、权限转换等所需步骤；最后由对应权限主体取得每枚 Flag。
4. 检查测试是否通过 `docker exec cat /root/root.txt` 等内部方式直接取得 Flag，或通过 SQL 直接植入利用结果。这些只能作为镜像完整性/种子测试，不能作为玩家攻击链 E2E。
5. 每个阶段必须断言预期结果和 Flag；不能只断言 HTTP 200、容器 healthy 或内部文件存在。
6. 使用全新容器和数据卷执行每个 Web/User/Root 目标的玩家路径；确认测试从玩家可见入口开始，不复用其他 Challenge 的会话、数据库改动或容器状态。需要重启的场景另行验证持久化。此项属于运行时 E2E，不属于题面文案检查。
7. 运行当前分支最新 HEAD 的工作流。引用具体 GitHub Actions Run URL、job、step 和结论。
8. 若 E2E 仅覆盖部分链路，明确标记“部分路径通过”，不得写“完整 E2E 通过”。

### D. 修复与验收
1. 优先修复阻断上线的问题：错入口、错答案、Quiz 脱节、Hint 误导、利用路径不成立、Flag 泄露、E2E 假阳性。
2. 最小范围修改正文/Quiz/Hint/Docker 实现/测试；不要因追求完美做无关重构。
3. 每个修复独立提交，记录修改原因和证据。
4. 按改动范围执行针对性验收：仅正文、Summary、Quiz 标题/措辞或 Hint 的纯文案修改，且 Flag、入口、答案映射、利用路径、镜像与运行配置均未变化时，复核 diff 和现有证据即可，复用仍对应当前实现的历史绿色 E2E，不重跑 Docker E2E。Quiz 的 Question/Hint 内容变化可执行静态内容/解析器检查；Flag、入口/Host/端口、答案映射、利用路径、Docker/应用/运行配置、E2E 测试逻辑变化，或既有证据不覆盖当前目标时，才运行受影响的针对性测试；只有运行时链路或多个阶段的覆盖确实受影响时，才重跑完整 E2E。
5. 任何无法完成真实验证的项目必须标为 BLOCK/待验证，不能假称通过。

## 记录格式

每道 Challenge 记录：
- Lab / Challenge 路径
- 本次审查的 HEAD SHA
- 原始靶机/组件/版本
- 公开 Writeup 来源 URL、作者、日期
- 公开利用路径（按阶段）
- 本地 Docker/应用实现证据（文件路径、行号）
- 正文问题
- Quiz：问题、当前答案、正确答案、依据
- Hint 是否正确引导
- Web 入口实测（URL、HTTP 状态、Host/端口验证）
- 正文/Quiz/Hint 阶段表达与引导质量结论
- E2E 独立运行验证（新容器/新 volume；按该 Challenge 的真实路径取得对应 Flag）
- E2E 真实路径、Flag 阶段断言、Run URL
- 判定：PASS / FIX / BLOCK / N/A
- 修复 commit 和复验结果

## 上线门槛

- 所有计划上线的 Challenge 正文、Quiz、Hint 和入口均已核实。
- 所有 Flag 答案与运行时一致，且能按预期路径取得。
- Web 入口真实可访问，hosts 要求与实现相符。
- 公开 Writeup 的关键步骤均能在本地实现中找到对应证据，或明确记录为改编。
- 所有宣称完整的 E2E 都真正执行玩家路径并取得预期 Flag。
- 不存在未解释的 BLOCK 项。
- 不要求 Writeup 存在；Writeup 文件不是上线门槛。

## 收尾流程（必须执行）
1. 完成清单全部项目，输出可上线 / 修复后上线 / 阻断上线分类。
2. 删除临时审查文件：
   - `docs/AI_MAIN_LAB_RELEASE_AUDIT_CHECKLIST.md`
   - `docs/AI_MAIN_LAB_RELEASE_AUDIT_PROMPT.md`
3. 检查 git diff，确认只剩实际靶机/Challenge/Quiz/Hint/入口/E2E 修复，不包含审查清单和提示词。
4. 运行最终相关 CI 和镜像构建检查。
5. 创建 PR，将本分支合并到 main；合并后核对 main SHA、Actions 和镜像发布情况。
6. 不得在审查未完成前提前删除清单/提示词或合并。