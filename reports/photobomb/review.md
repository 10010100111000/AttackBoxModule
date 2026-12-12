# Photobomb 后审查记录

## 审查范围

- Lab：photobomb
- 当前审查分支：review/photobomb
- 参考实现提交：main 上的 Photobomb 实现及其后续修复 PR
- 原题参考：[0xdf — HTB: Photobomb](https://0xdf.gitlab.io/2023/02/11/htb-photobomb.html)
- 当前状态：**进行中，尚未达到可合并条件。**
- 最新 main 同步：main commit `b78911cdea09301b19ba9d19d7288dec3eb72ae7` 已合入审查分支，merge commit `ff92d0233de15d29432134d083f886439d85776c`；当前分支 behind_by 为 0。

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

- \`challenges/photobomb-image-conversion/writeup.md\`：已补齐，从 HTTP/80 入口开始，包含 JavaScript 凭据发现、Basic Auth、正常图片转换、filetype 命令注入、wizard 身份验证和 User Flag 获取。
- \`challenges/photobomb-path-hijack/writeup.md\`：已补齐，从干净靶机开始，包含初始侦察、Web 入口、命令执行身份、sudo 授权、维护脚本、Bash 配置、PATH Hijacking 和 Root Flag 验证。
- \`challenges/photobomb/writeup.md\`：仍缺少独立整机 Challenge 题解。Lab 级 Writeup 不能替代玩家可见的 Challenge 专项 Writeup。

两份已写入的题解使用当前 Lab 的实际参数、静态文件回显方式和当前 Flag 路径，不要求玩家预先拥有 Shell；示例 Flag 仅使用占位符。

## 尚未完成的事项

1. Photobomb 综合 Challenge 的独立 Writeup 仍未创建。完整的命令注入与 PATH 提权内容在两个专项 Writeup 中已经写入，但本轮综合 Writeup 的 GitHub 文件创建操作被安全检查拦截，未通过其他方式绕过。
2. 本分支新增的 Flag 生成器单元测试、Flag/Quiz 一致性检查、镜像构建、桌面浏览器和攻击链 CI 尚未获得本轮成功结果。
3. 既有 E2E 在一个干净实例上执行完整 User-to-Root 路径；它证明两枚 Flag 可通过完整链取得，但尚未分别在三个独立 Challenge 的干净实例上运行专属路径。
4. 本分支的工作流文件已从 main 的干净版本重建，并加入只校验 Flag Quiz 的逻辑；最新修订尚未触发并通过 Actions。

## 当前结论

**Photobomb 后审查尚未完成，不应合并。** 两份专项 Writeup 已经提供完整可执行步骤；综合 Challenge Writeup 和本轮 CI 验收仍是交付阻塞项。未修改靶机应用代码、漏洞行为、Flag 值或初始化机制。
