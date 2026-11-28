# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：main，2026-11-29。更新状态时先更新 catalog，再同步本文统计与下一台顺序。

## 当前总览

- **27 台 Lab**
- **15 台当前统一 E2E 通过**
- **11 台待完成**
- **1 台当前 E2E 失败**
- 历史 `lab_ci_status`：24 台 `full_chain_ci`、2 台 `partial`、1 台 `unverified`

## 已通过当前统一 E2E

以下 15 台已经由独立攻击端通过真实网络入口完成预期攻击链并取回精确 Flag。不要重复制作或重新排入待办。

| Lab | E2E 证据 |
|---|---|
| Alert | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46174585608) |
| Base | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46022242878) |
| Bashed | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172107125) |
| Bike | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45899322346; https://github.com/10010100111000/AttackBoxModule/actions/runs/45899503806) |
| Bountyhunter | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46066236397) |
| Cap | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46066988029) |
| Cursed Stale Policy | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46173478010) |
| Devvortex | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46017292203) |
| Editorial | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46053249839) |
| Goodgames | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46011059390) |
| Nibbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172765294) |
| Precious | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45902207628) |
| Shocker | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248) |
| Usage | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46166974469) |
| Intense | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46028110921) |

## 其余 main Lab

| Lab | 当前 E2E | 备注 |
|---|---|---|
| Openadmin | pending | OpenNetAdmin 18.1.1 原生 xajax、SSH、内部应用和 sudo nano 链保留。当前单实例 E2E 的 Challenge 一致性及两个镜像构建通过，独立攻击端已验证至 Joanna/User Flag；Root 阶段因 Expect 脚本未使用调用方传入的临时私钥路径而失败。修复并重新通过完整 E2E 前不得标记 passed。 |
| Pebbles | pending | PG Pebbles 已有真实 ZoneMinder 1.29.0 / MySQL 5.7 原版服务、SQLi → INTO OUTFILE → PHP → MySQL UDF → 容器 Root 实现；历史原版整栈 CI 与优化镜像 CI 通过。已补正式 Camera Database Challenge 和 writeup。原题只有 /root/proof.txt 最终 Flag，不虚构 User Flag。CI UDF helper 曾由测试 harness 通过 docker cp 预置到临时容器；玩家路径需通过已取得的 www-data 命令执行能力从攻击者 HTTP 服务传入真实 UDF 库，再经 SQLi 写入 plugin_dir。当前统一 E2E 仍 pending； |
| Photobomb | failed | Photobomb 已完成实现：真实 Sinatra system() / ImageMagick 命令注入与 sudo SETENV + 相对 find 的 PATH 劫持链均在真实组件中。现有历史 full-chain CI 证据保留。新增的单实例攻击端 E2E 对 User 和 Root 请求复用了相同 300x200 输出文件名，导致第二次请求命中 resized_images 缓存、system() 未执行；这是测试脚本假阴性，不是 Root 漏洞失败。源码审查确认 sudo/PATH 提权路径可行。当前 Worker 未验收。 |
| Union | pending | 真实 MariaDB UNION 与 LOAD_FILE → iptables / SSH → HTTP 头 sudo UID0； |
| Validation | pending | Validation 已补正式双阶段 Challenge 与 writeup。真实二阶 SQLi（参数化 INSERT 后在账户页不安全 SELECT）、MariaDB LOAD_FILE/INTO OUTFILE、PHP-FPM 执行、配置凭据复用及原生 su Root 均由真实组件实现。历史 CI 已验证各组件行为，但没有当前统一标准的独立网络攻击者完整链 E2E；e2e_ci_status 保持 pending。生产必须注入 VALIDATION_STATIC_USER_FLAG / VALIDATION_STATIC_ROOT_FLAG 并令答案一致。 |
| Funnel | pending | FTP/SSH/PostgreSQL 数据库隧道；并非主要 Web 题，单枚数据库 Flag |
| Django Debug Xss | pending | Harbor Registry Challenge 与 writeup 已补齐。真实 Django 1.11.4 DEBUG 技术错误页 XSS（CVE-2017-12794）、PostgreSQL 唯一约束异常、编辑审阅 bot 的真实 Chromium 会话与受保护 Flag 回调路径保留；历史 full-chain CI 和 Django 1.11.5 修复版负向对照通过。当前统一 E2E 仍 pending；.release-blocked 继续保留，不涉及本次 Challenge 文档集成。 |
| Wondercms Xss | pending | 真实 WonderCMS 3.4.2 属性上下文 XSS；容器内非特权 Bot、独立玩家提交表单、真实管理员浏览器访问、受保护 Flag 经 XSS 回传完整链 CI 通过。生产 Worker 网络/资源仍待验证。 |
| Nodeblog | pending | HTB NodeBlog Web-only reconstruction; native MongoDB operator NoSQLi, real libxml2 XXE, vulnerable node-serialize 0.0.4 Cookie RCE and Web-only flag passed two fresh-instance independent HTTP attack-chain CI. Real source based on 2022 writeups, not original HTB private app. No root/sudo/SSH, no additional capabilities. Build image 165215162 bytes; runtime ~135-137 MiB. |
| Zipping | pending | HTB Zipping Web-only reconstruction: real PHP ZipArchive and Info-ZIP symlink extraction (different from original 7z), genuine MariaDB UNION/FILE plus PHP LFI. Two isolated fresh HTTP attack chains passed with distinct Web Flags. No SSH, sudo, Linux root or added Capability. Worker integration unverified. |
| Soccer | pending | Web-only Soccer reconstruction CI PASS: original TFM 2.4.3 native PHP upload -> real nginx vhost discovery -> WebSocket and MariaDB boolean blind SQLi -> per-instance Web Flag. Two separate fresh instances solved by network-only attacker. Image 165242892 bytes, memory 118 MiB / 117.3 MiB; |
| Trick | pending | HTB Trick independent reconstruction. Real BIND AXFR/PTR, PHP/MariaDB SQLi and FILE privilege, PHP-FPM LFI under michael, OpenSSH key foothold and real Fail2ban action misconfiguration. NET_ADMIN is required only inside this target's private network namespace. Awaiting independent CI and Worker verification. |

## 状态定义

- `e2e_ci_status=passed`：独立攻击端通过真实网络入口完成预期路径，并精确取回当前 Flag。
- `e2e_ci_status=pending`：尚无当前统一标准下的通过记录。
- `e2e_ci_status=failed`：最近一次当前 E2E 失败；需区分靶机缺陷与测试 harness 缺陷。
- `lab_ci_status`：历史 CI 分类，不代替当前统一 E2E 结果。

## 下一步

**下一台：OpenAdmin。** 当前已有真实 xajax RCE、凭据复用、SSH 隧道和 Joanna/User 阶段。先检查并修正 Root 阶段 Expect 测试脚本的临时私钥路径传递问题，再由单实例独立攻击端完成完整链验收。

后续顺序再评估 Pebbles、Photobomb、Validation、Union、Django Debug XSS、WonderCMS、NodeBlog、Zipping、Soccer、Trick。每次只处理一台，优先复用已有靶机与 Challenge，不重复建设相同环境。

## 文档入口

- [靶机制作与 CI 操作规程](LAB_PRODUCTION_PLAYBOOK.md)：逐台执行、工程约束和会话交接。
- [Web 靶机课程设计](WEB_LAB_DESIGN.md)：知识分类、技能梯度和选题原则。
- [结构化靶机状态与 backlog](../catalog/web-curriculum.json)：唯一结构化状态来源。
- [技能分类表](../catalog/web-competencies.json)：技能 ID 和验收目标。
- `labs/<slug>/README.md` 与 `writeup.md`：各靶机实现说明与解题记录。
