# Photobomb 后审查记录

## 审查范围与状态

- Lab：photobomb
- 审查分支：review/photobomb
- 交付 PR：[ #289 — Photobomb 后审查 ](https://github.com/10010100111000/AttackBoxModule/pull/289)
- 最新 main：91d60f4438650038af8d61090e86a32dea4ceecc
- 同步提交：9af2c587f0b08a23ff34de934a46809a33bcc1fc；当前 behind_by = 0。
- 最终状态：**后审查与自动化验收通过，PR 尚未合并。**

本轮只检查 Lab 实现、正常业务、三道关联 Challenge、Flag 生成与同步、玩家 Writeup 和独立攻击链，不涉及 Worker 部署或生产网络。

## 真实实现核查

- 运行环境：Ruby 2.7.8 / Alpine 3.16、Sinatra 2.0.8.1、WEBrick 1.6.1、Nginx、ImageMagick、OpenSSH 和 sudo。
- Nginx 对 /printer 使用真实 HTTP Basic Authentication；技术支持凭据线索位于公开的 photobomb.js。
- Sinatra 的 POST /printer 对 filetype 使用前缀正则检查，再将其拼接进 ImageMagick 命令字符串并交给 system()。这是实际 shell 命令注入，不是模拟接口。
- Web 应用以 UID 1000 的 wizard 身份运行；User Flag 属于该账户。
- sudoers 允许 wizard 免密以 root 身份执行 /opt/cleanup.sh，并设置环境变量。
- cleanup.sh 使用未限定绝对路径的 find；维护脚本在 wizard 可写的工作目录中运行。结合 sudo SETENV 和 PATH 搜索，能够真实触发高权限程序替换。
- Root Flag 位于 root 所有的文件中。入口脚本只检查镜像中烘焙的 Flag，不在运行期生成或轮换。

原题 Sinatra 应用没有公开的官方源码仓库。当前 Lab 根据公开页面、JavaScript、请求行为和公开 Writeup 独立重建。当前容器使用 Alpine/Ruby/Nginx 组合，并非原题 Ubuntu 主机的逐字节副本。Docker 构建中的 Picsum 图片是替代素材，不是原题原始照片。

## Challenge 复审与修订

| Challenge | 复审发现 | 修订结果 |
|---|---|---|
| Photobomb | 缺少完整元数据和 Guided Mode 过程检查点 | 补齐分类、标签、摘要；增加可观察的 wizard 身份和 find 程序问题 |
| Image Conversion | 缺少明确 HTTP 入口和过程检查点 | 补齐 Web Security / Command Injection；明确 HTTP/80 入口；增加执行身份问题 |
| Maintenance Path | 原题面假设玩家已获得 wizard Shell，不能独立从初始状态开始 | 移除预置 Shell 前提；从公开服务开始；补齐 Linux Privilege Escalation 分类和 find 程序问题 |

三道 Challenge 均复用当前版本的 User / Root Flag，不另建靶机镜像，也没有轮换已发布 Flag。

## 三份玩家 Writeup

- challenges/photobomb/writeup.md：综合路径，从初始侦察、JavaScript 凭据发现、Basic Auth、正常图片转换、命令注入和 User Flag，继续到 sudo 枚举、维护脚本分析、PATH Hijacking 和 Root Flag。
- challenges/photobomb-image-conversion/writeup.md：独立 Web 题解，完整覆盖 HTTP 入口、正常转换、filetype 输入处理、命令执行身份确认和 User Flag。
- challenges/photobomb-path-hijack/writeup.md：独立提权题解，从全新靶机开始，包含 Web foothold、sudo 授权、维护脚本、Bash 配置、PATH Hijacking 和 Root Flag。

三份题解均包含可复制的命令和紧邻的关键输出，不要求玩家预先拥有 Shell。示例 Flag 使用占位符，玩家应提交当前实例实际返回的值。

## Flag 生成器与 CI 修订

原有 Flag 生成器会把 Challenge 文件中所有 answer 行都当成 Flag。加入 Guided Mode Question 后，会错误覆盖过程问题的标准答案。

本轮修复为只更新 kind: flag Quiz，保留 kind: question 的答案；新增单元测试覆盖 Question 答案保留和 Flag Quiz 数量校验。CI 的 Manifest 检查也按 Quiz 类型读取 Flag 答案，并验证 Challenge 的 Lab、Category、Tags 和三份 Writeup 存在。

独立攻击端增加 user、root、integrated 三种场景。E2E 先在独立实例运行桌面浏览器验收，再分别启动三台全新靶机：
- User-only：通过 Web 命令注入取得精确 User Flag。
- Root-only：从初始状态取得 Web foothold，通过 sudo SETENV 和 PATH Hijacking 取得 Root Flag，不读取或依赖 User Flag。
- Integrated：从初始状态完整取得 User 和 Root 两枚 Flag。

## 最终自动化验收

<badge>GitHub Actions 全部通过</badge>

- Flag 生成器单元测试：PASS。
- Manifest、镜像烘焙种子和三个 Challenge Flag Quiz 映射：PASS。
- 目标镜像与独立攻击端构建：PASS。
- 桌面 Chromium 业务验收：PASS：首页、六个产品卡片、价格估算、12 张图片、完整预览、帮助页、Basic Auth 和真实 PNG 打印。
- Image Conversion 独立全新实例：PASS，精确 User Flag。
- Maintenance Path 独立全新实例：PASS，Root-only 路径直接取得精确 Root Flag。
- Photobomb 综合题独立全新实例：PASS，精确 User + Root 两枚 Flag。
- Lab 镜像构建与健康检查：[Actions #49007333688](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333688)。
- 独立 Challenge E2E 与桌面浏览器：[Actions #49007333619](https://github.com/10010100111000/AttackBoxModule/actions/runs/49007333619)。

### 资源观测

| 项目 | CI 实测 | 限制 |
|---|---:|---:|
| 目标镜像 | 75,758,064 bytes（约 72.3 MiB） | 140 MiB |
| 攻击端镜像 | 18,092,836 bytes（约 17.3 MiB） | 单独构建 |
| 目标运行内存 | 25.39–25.60 MiB | 192 MiB |
| 目标进程数 | 10 PIDs | 128 PIDs |

中间一次 CI 发现 Flag 未写入 GITHUB_OUTPUT，导致攻击端拿到空值。已修复变量导出，并在最终 Actions #49007333619 上重新通过全部浏览器和三条独立攻击链。该问题属于测试工作流变量传递，不是靶机利用链缺陷。

## 已知限制

Docker 构建仍从 Picsum 获取 seeded 替代图片；素材不是原题原始照片，目前也没有逐张固定 SHA-256 和摄影者元数据。README 已明确记录这一重建差异。它不影响本轮实际服务、漏洞链、Flag 或业务验收。

## 结论

**Photobomb 后审查完成。** 三道 Challenge 的元数据、独立初始状态、三份玩家 Writeup、Flag 同步、正常业务和完整攻击链均已验收通过。PR #289 已准备好供审阅，当前保持未合并状态。
