# Alert 自动检查与修订记录

## 范围与来源

- Lab：alert
- 首次引入实际实现：commit d784e1fc5388a9f671975b8dbe37132079d84763，2026-11-24 22:42:32 UTC（PR #21）。
- 当前复审分支：review/alert；基线：main commit 93b5fa5cf59e49d10105d9eeef896ab232cc3ff6。
- 关联 Challenge：1 道，challenges/alert/Blind-Review.md；独立玩家题解：challenges/alert/writeup.md。
- 原题公开参考：0xdf，HTB: Alert（2025-03-22），https://0xdf.gitlab.io/2025/03/22/htb-alert.html。当前 Lab 不是原始 HTB 镜像的逐字节复制；README 明确说明原始 PHP 私有站点资源不可用，当前业务 glue 为独立重建，原题 Linux/Apache Basic Auth/SSH/cron 提权部分不在本题范围。

## 当前实现核对

- Dockerfile：PHP 8.2 Alpine 3.23；真实 Python-Markdown 3.7；pyppeteer 2.0.0 与 Chromium headless shell；服务用户 www-data 与独立 alertbot。
- visualizer.php：接受 .md 上传，生成随机文件名并持久化；渲染器使用真实 Python-Markdown，未启用 HTML Sanitization，原始 HTML passthrough 生效；分享地址使用 link_share 参数。
- contact.php：验证 email 和消息长度，将消息写入 /srv/alert/messages，并写入 /run/alert/queue；消息经 htmlspecialchars 存储，Bot 使用 html.unescape 后识别链接。
- bot/review.py：每秒轮询队列，只识别 alert.htb、127.0.0.1 或 localhost 的分享 URL；随后提取 path/query，使用容器内 BASE=http://127.0.0.1:8080 的真实 Chromium 打开分享页面。Bot 进程使用 alertbot，不是 Worker。
- messages.php：仅接受 REMOTE_ADDR 为 127.0.0.1 或 ::1；将 file 参数直接拼接到消息目录并调用 file_get_contents，没有 canonical path/目录边界验证。外部攻击端直接访问返回 403；管理员浏览器的同源请求来自 loopback。
- Flag：私有文件 /opt/alert/private/web-flag.txt；启动脚本检查其格式；0.1.0 Manifest、labs/alert/flags/user.txt 和唯一 Challenge Flag answer 一致。
- tests/browser_proof.py：独立 HTTP 攻击端上传带原始 HTML 的 Markdown，提交分享链接到 Contact，等待真实目标 Chromium 执行脚本，访问 loopback reader 的路径穿越结果，再向攻击端回调并精确比对 Flag。测试不是直接读取目标文件或模拟浏览器。

## Challenge 与玩家内容复核

- 唯一 Challenge 原先缺少 category 与 tags；已补为 Web Security，Tag 为 XSS、Path Traversal。
- 增加两道客观 Guided Questions：分享 URL 参数 link_share；从攻击沙箱直接访问消息读取页的 HTTP 状态码 403。两项均可通过正常功能和可见 HTTP 响应发现，不依赖源码。
- 保留原 Flag Quiz 与现有答案；与 0.1.0 Manifest 精确一致。正文没有给出隐藏 URL、路径、Payload 或 Flag 位置。
- 原 Writeup 只有原理和步骤摘要，缺少实际上传请求、Contact 请求、回调接收端及完整 Flag 回传操作。已重写为从初始状态开始的中文操作型题解：普通访问/403 对照、Markdown 上传和分享、目标可达的回调监听器、原始 HTML Stored XSS、Contact 队列触发、管理员浏览器访问 loopback reader、路径穿越和 Flag 回传；解释各信任边界与修复原则。
- Writeup 使用当前实现中的真实文件路径和路由：/visualizer.php、/contact.php、/messages.php、/opt/alert/private/web-flag.txt；Contact 提交使用 Bot 当前识别的 alert.htb 主机名。Bot 实际只取 URL path/query 并访问内部 127.0.0.1:8080，不依赖攻击沙箱解析 alert.htb。
- 回调接收端必须从靶机 Lab 网络可达。E2E 在隔离 Docker 网络中以 attacker:9090 作为接收端；生产 AttackBox/VPN 网络中的具体路由与 ACL 不属于本仓库，尚未验证。题解已要求使用 Lab VPN/内网地址，不建议暴露公网监听端口。

## 验证与边界

- 已检查历史完整 E2E [#46174585608](https://github.com/10010100111000/AttackBoxModule/actions/runs/46174585608)：completed / success；测试提交为 fcc17bebacf7a6485492e2afcf7989c2585852f0。该工作流包含目标镜像构建、单实例启动/健康检查、独立攻击端、真实目标 Chromium 执行及精确 Flag 回调断言。
- 该 E2E 是一条完整独立 HTTP/browser 路径，不是单纯静态或容器内读取 Flag 的工程检查。
- 本次只修改 Challenge 元数据/Quiz、玩家 Writeup、内部报告和 catalog 验证与课程映射记录；没有修改应用、Bot、依赖、Dockerfile、Flag、Manifest、初始化数据或 E2E。因此按 AGENTS.md 规则，本次不重跑完整 E2E。
- 本轮没有验证 Worker 部署、生产路由、AttackBox 到目标的回连 ACL，也没有进行移动端审查。README 所列 release-blocked 标记属于 Worker/Web grading 与生产集成门禁，不等于本地 Lab E2E 未通过。

## 最终结论

**源码与玩家内容核对：PASS。** 现有单实例真实浏览器 E2E：PASS。Challenge 头部、Tag、客观 Quiz、Flag/Manifest 一致性及从初始状态可跟随的操作型 Writeup 已补齐。回调网络在生产 Lab 网络中的可达性仍需平台/Worker 集成验收；不将其描述为已验证。


## Flag 生成器兼容性修正（2026-12-12）

- 新增两道 kind: question 后，Alert 原 Flag 生成器仍将整个 Challenge 中所有 answer 行都视为 Flag 答案，导致 PR E2E 在 Flag 生成阶段失败（#48986671755，错误：expected exactly one Alert Challenge answer, found 3）。这不是靶机运行链失败，而是生成器未适配多个 Guided Questions 的缺陷。
- 已修复 scripts/generate_alert_release.py：先识别独立 quiz block，只在唯一 kind: flag 区块中更新 answer，并验证该区块恰好有一个 answer；不再改写 Question 答案。
- 修复后的专用 Alert E2E 已重新触发（#48987164721），当前待运行。只有该工作流成功后，才将本 PR 的 Flag 生命周期/Challenge 一致性视为最终通过。本轮不重跑生产 Worker 或部署。


## 自动化验收口径更新（2026-12-12）

- 仓库不再设置 `manual_validation`、人工 reviewer 或人工签字状态；源码、题面和 Writeup 核对属于代理执行的工作，不构成独立验收门槛。
- 本 Lab 的行为验收以独立 HTTP 攻击端、真实目标 Chromium、精确 Flag 回调的专用 E2E 为准。题面/Writeup/报告变更不改变运行行为时，执行结构与 Flag/Manifest/Quiz 一致性检查即可。
- 此前 #48986671755 暴露 Flag 生成器把 Question 的 answer 也替换的问题；生成器现已限定只更新唯一 `kind: flag` 区块。#48987164721 随后暴露工作流仍把整个 Challenge 的 answer 列表当作只有一个 Flag 的问题；本次修正为仅从唯一 Flag Quiz 提取答案。修复后的专用 E2E 需要在当前分支新提交上通过，才可结项。


## Workflow integrity and latest automated acceptance

- The first workflow update left a duplicated tail after the final `Summarize` step, so GitHub could not create a job for run #48989964963. This was a workflow-file syntax/integrity issue, not a Lab exploit failure.
- Removed the duplicated trailing YAML content in commit `1d2c5b25a83284173505e806fcc12af680eca5a2`. The Alert-specific PR E2E completed successfully as [#48990090648](https://github.com/10010100111000/AttackBoxModule/actions/runs/48990090648). The job passed versioned Flag generation/idempotency, Manifest-to-Flag-Quiz consistency, target image build, isolated target health, and the real HTTP/browser exploit with exact Flag callback.
- The review branch is synchronized with main `d69686098922beaf6b1acba47a2defcbcb2e3f4f` (`behind_by: 0`). The catalog no longer contains manual reviewer state; automated CI and the actual player-side E2E are the acceptance evidence.


## Latest E2E evidence in curriculum catalog

The Alert catalog entry now points to E2E run #48990090648 and commit `1d2c5b25a83284173505e806fcc12af680eca5a2`. The Devvortex catalog entry is not modified by this Alert PR; its latest post-sync evidence remains scoped to PR #273.
