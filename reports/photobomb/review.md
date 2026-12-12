# Photobomb 后审查记录

## 审查范围

- Lab：photobomb
- 当前审查分支：review/photobomb
- 参考实现提交：main 上的 Photobomb 实现及其后续修复 PR
- 原题参考：[0xdf — HTB: Photobomb](https://0xdf.gitlab.io/2023/02/11/htb-photobomb.html)
- 当前状态：**后审查与自动化验收通过，PR #289 已准备好供审阅；尚未合并。**
- 最新 main 同步：main commit `91d60f4438650038af8d61090e86a32dea4ceecc` 已合入审查分支，merge commit `9af2c587f0b08a23ff34de934a46809a33bcc1fc`；当前分支 behind_by 为 0。

本轮只检查 Photobomb 的实际运行实现、三道关联 Challenge、Flag 生成与同步、正常业务和玩家侧验收，不涉及 Worker 部署或生产网络。

## 当前实现核查

### 真实服务与漏洞边界

- 运行环境：Ruby 2.7.8 / Alpine 3.16、Sinatra 2.0.8.1、WEBrick 1.6.1、Nginx、ImageMagick、OpenSSH、sudo。
- Nginx 对 /printer 执行 HTTP Basic Authentication；凭据线索位于公开的 photobomb.js。
- Sinatra 的 POST /printer 先用前缀正则检查 filetype，再将其拼入 ImageMagick 命令字符串并交给 system 执行。该行为是实际 shell 命令注入，不是判断 Payload 的模拟接口。
- Web 应用以 UID 1000 的 wizard 运行；User Flag 由该账户读取。
- sudoers 为 wizard 授予免密执行 /opt/cleanup.sh 的 root 权限，并允许 SETENV。
- cleanup.sh 最后使用未限定绝对路径的 find；/opt/.bashrc 还禁用了 Bash 内建 [。当前 E2E 使用 find 的 PATH 查找行为完成 Root 路径。
- Root Flag 位于 root 所有的文件中；镜像初始化脚本只校验已烘焙 Flag，不在运行期生成或轮换。

### 与原题的差异

原题 Sinatra 应用没有公开的官方源码仓库。本仓库根据公开页面、JavaScript、请求行为和公开 Writeup 独立重建业务路由；当前容器使用 Alpine/Ruby/Nginx 组合，不能把原题 Ubuntu 主机的服务指纹当作当前镜像事实。

当前镜像保留真实 ImageMagick 转换、Ruby system 调用、sudoers、Bash 和 PATH 解析。打印命令的执行结果可以通过应用现有静态目录读取，不需要反向 Shell。Docker 构建使用 Picsum 的 seeded 图片替代原题图片；这些文件不是原始照片，且目前没有逐张 SHA-256 与摄影者元数据固定记录。

## 三道 Challenge 的复审发现

| Challenge | 原问题 | 本轮修改 |
|---|---|---|
| Photobomb | 缺少 category / tags；缺少 Guided Mode 过程检查点 | 补齐 Linux Privilege Escalation 分类、Command Injection / Sudo / PATH Hijacking 标签，并添加可从实际执行结果确认的 wizard、find 问题 |
| Image Conversion | 缺少 category / tags；纯 Web 题没有明确 HTTP 入口；缺少过程检查点 | 补齐 Web Security / Command Injection，明确 HTTP/80 入口，并添加执行身份问题 |
| Maintenance Path | 正文声称玩家已经获得 wizard 权限，违反每题从靶机初始状态独立开始的规则；缺少 category / tags | 移除预置 Shell 前提，要求从公开服务开始；补齐 Linux Privilege Escalation 分类与实际考点标签，并添加 find 问题 |

三道 Challenge 的 Flag 仍复用当前版本的 User / Root 两个目标，没有轮换已发布答案。

## Flag 同步器与 CI 修订

原有 generate_photobomb_release.py 将一个 Challenge 文件中的所有 answer 行都视为 Flag。增加 Guided Mode Question 后，这会把 question.answer 也替换成 Flag，导致过程问题失效。

本分支已修改同步逻辑：只更新 kind: flag 的 Quiz，保留 kind: question 的答案；新增单元测试验证问题答案不被覆盖、Flag Quiz 数量必须符合预期。E2E 工作流的 Flag 一致性检查也改为只读取 kind: flag 的答案，并检查 Challenge 的 category、tags 和 lab 元数据。

以上新测试尚未在本分支的 GitHub Actions 上运行；需通过 PR 工作流验证。

## 正常业务与既有 CI 证据

现有桌面浏览器验收覆盖：

- 首页导航；
- 产品目录与服务端价格估算；
- 估算输入校验；
- 12 张本地图片及完整预览；
- 帮助页面；
- HTTP Basic Authentication；
- 正常 PNG 图片转换下载。

既有最新完整工作流证据：

- [Photobomb E2E #47623055131](https://github.com/10010100111000/AttackBoxModule/actions/runs/47623055131)：success。浏览器验收、镜像构建及单实例 Web-to-Root 攻击链均通过。
- [主分支镜像发布 #47623055157](https://github.com/10010100111000/AttackBoxModule/actions/runs/47623055157)：success。

这些是 2026-12-06 的既有证据，不代表本分支新修改已经通过 CI。

## 本轮 Writeup 进展

- \`challenges/photobomb-image-conversion/writeup.md\`：完整覆盖 HTTP/80 入口、JavaScript 凭据发现、Basic Auth、正常图片转换、filetype 命令注入、wizard 身份验证和 User Flag 获取。
- \`challenges/photobomb-path-hijack/writeup.md\`：从干净靶机开始，完整覆盖初始侦察、Web 入口、命令执行身份、sudo 授权、维护脚本、Bash 配置、PATH Hijacking 和 Root Flag 验证。
- \`challenges/photobomb/writeup.md\`：已补齐综合路径，从初始侦察开始，连续覆盖命令注入、User Flag、sudo 检查、维护脚本分析、PATH Hijacking 和 Root Flag。
- 三份 Writeup 都使用当前 Lab 的真实参数、静态文件回显方式和 Flag 路径；示例 Flag 仅使用占位符，不要求玩家预先拥有 Shell。

## 本轮 CI 与独立验收修订

1. Flag 生成器只更新 \`kind: flag\` Quiz 的答案，不再覆盖 Guided Mode Question 的答案。
2. 新增单元测试，覆盖保留 Question 答案和 Flag Quiz 数量校验。
3. E2E 的 Manifest/Challenge 校验按 Quiz 类型提取 Flag 答案，并验证 Lab、Category、Tags 和三份 Writeup 存在。
4. 攻击端增加 \`user\`、\`root\`、\`integrated\` 三种模式。
5. CI 先在独立干净实例执行桌面浏览器验收，再分别启动三台全新靶机执行 User-only、Root-only 和综合攻击链。Root-only 不要求先取得或提交 User Flag。
6. 修正 Actions 表达式，恢复有效的 GitHub Expression 插值。

本地使用当前生成器实现和隔离 Challenge fixture 运行单元测试：2 项通过；另验证版本首次生成、重复运行复用 Manifest、Flag 种子和 Challenge Flag 答案同步均通过。该本地测试不替代 GitHub Actions 的 Docker/Chromium/E2E 验收。

## 最终验收结果

- **Flag 生成器单元测试：PASS** — CI 运行 \`test_generate_photobomb_release.py\`，覆盖只更新 Flag Quiz、保留 Question 答案和 Flag Quiz 数量校验。
- **Manifest / 镜像种子 / Challenge Flag Quiz：PASS** — 当前 PR 的 0.0.0-ci 临时版本通过格式、数量、唯一性和逐题映射校验。
- **目标镜像与攻击端镜像构建：PASS** — 目标镜像 75,758,064 bytes；非 root 攻击端镜像 18,092,836 bytes。
- **桌面 Chromium 业务验收：PASS** — 首页、六个产品卡片、价格估算、12 张图片、完整预览、帮助页、Basic Auth 和真实 PNG 打印均通过。
- **Image Conversion：PASS** — 独立全新实例中完成 Web 入口发现、命令注入、wizard 身份验证和精确 User Flag 获取。
- **Maintenance Path：PASS** — 独立全新实例中完成 Web foothold、sudo SETENV 枚举、维护脚本检查、PATH Hijacking、UID 0 和精确 Root Flag 获取；不读取或依赖 User Flag。
- **Photobomb 综合题：PASS** — 第三个独立全新实例中完整取得 User 与 Root 两枚精确 Flag。
- **资源观测：PASS** — 三个攻击场景的目标运行内存约 25.39–25.60 MiB、10 PIDs；目标限制为 192 MiB / 128 PIDs。
- **Lab 镜像构建与健康检查：PASS** — [#49007333688](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333688)。
- **独立 Challenge E2E 与浏览器验收：PASS** — [#49007333619](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333619)。

中间一次 CI 尝试发现 Flag 值未导出到后续攻击步骤，导致测试端收到空值。已在提交 \`8bdfea02c6730624a3eb10959538233bd090a783\` 修复 \`GITHUB_OUTPUT\`，最终上述完整 E2E 成功。该失败是测试工作流变量传递问题，不是靶机攻击链失败。

## 已知限制

Docker 构建仍从 Picsum 获取 seeded 替代图片；图片并非原题原始照片，且目前未逐张固定 SHA-256 与摄影者元数据。README 已明确记录该重建差异。该项不影响本次攻击链、Flag 或业务验收结果。

## 当前结论

**Photobomb 后审查通过。** 三道 Challenge 均有从初始状态开始的独立玩家 Writeup，三条独立攻击路径和桌面业务验收均已通过 GitHub Actions。PR [#289](https://github.com/10010100111000/AttackBoxModule/pull/289) 已准备好供审阅，当前未合并。