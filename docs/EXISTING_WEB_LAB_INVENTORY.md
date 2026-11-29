# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：main，2026-11-29。更新状态时先更新 catalog，再同步本文统计与下一台顺序。

## 当前总览

- **27 台 Lab**
- **19 台当前统一 E2E 通过**
- **7 台待完成**
- **1 台 E2E 已配置、等待首次完整运行**
- **0 台当前 E2E 失败**
- 旧字段 `lab_ci_status`：25 台 `full_chain_ci`、1 台 `partial`、1 台 `unverified`

## 已通过当前统一 E2E

以下 19 台已经由独立攻击端通过真实网络入口完成预期攻击链并取回精确 Flag。不要重复制作或重新排入待办。

| Lab | E2E 证据 |
|---|---|
| Alert | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46174585608) |
| Base | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46022242878) |
| Bashed | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172107125) |
| Bike | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45899322346) |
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
| Validation | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46192146157) |
| Intense | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46028110921) |
| OpenAdmin | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46182527173) |
| Pebbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46186287508) |
| Photobomb | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495) |

## 其余 main Lab

| Lab | 当前 E2E | 备注 |
|---|---|---|
| Union | configured | 一个镜像复用三道 Challenge：UHC Qualifier（UNION SQLi）、Hidden Credentials（LOAD_FILE / SSH User）、Firewall Header（HTTP Header command injection / sudo Root）。三枚 Flag 由 CI 版本化生成、烘焙到镜像并同步三个 Challenge；单实例独立攻击端 E2E 已配置，等待完整运行。 |
| Funnel | pending | FTP/SSH/PostgreSQL 数据库隧道；并非主要 Web 题，单枚数据库 Flag |
| Django Debug Xss | pending | Harbor Registry Challenge 与 writeup 已补齐。真实 Django 1.11.4 DEBUG 技术错误页 XSS（CVE-2017-12794）、PostgreSQL 唯一约束异常、编辑审阅 bot 的真实 Chromium 会话与受保护 Flag 回调路径保留；历史 full-chain CI 和 Django 1.11.5 修复版负向对照通过。当前统一 E2E 仍 pending； |
| Wondercms Xss | pending | 真实 WonderCMS 3.4.2 属性上下文 XSS；容器内非特权 Bot、独立玩家提交表单、真实管理员浏览器访问、受保护 Flag 经 XSS 回传完整链 CI 通过。 |
| Nodeblog | pending | HTB NodeBlog Web-only reconstruction; native MongoDB operator NoSQLi, real libxml2 XXE, vulnerable node-serialize 0.0.4 Cookie RCE and Web-only flag passed two fresh-instance independent HTTP attack-chain CI. Real source based on 2022 writeups, not original HTB private app. No root/sudo/SSH, no additional capabilities. Build image 165215162 bytes; runtime ~135-137 MiB. |
| Zipping | pending | HTB Zipping Web-only reconstruction: real PHP ZipArchive and Info-ZIP symlink extraction (different from original 7z), genuine MariaDB UNION/FILE plus PHP LFI. Two isolated fresh HTTP attack chains passed with distinct Web Flags. No SSH, sudo, Linux root or added Capability. |
| Soccer | pending | Web-only Soccer reconstruction CI PASS: original TFM 2.4.3 native PHP upload -> real nginx vhost discovery -> WebSocket and MariaDB boolean blind SQLi -> per-instance Web Flag. Two separate fresh instances solved by network-only attacker. Image 165242892 bytes, memory 118 MiB / 117.3 MiB; |
| Trick | pending | HTB Trick independent reconstruction. Real BIND AXFR/PTR, PHP/MariaDB SQLi and FILE privilege, PHP-FPM LFI under michael, OpenSSH key foothold and real Fail2ban action misconfiguration. NET_ADMIN is required only inside this target's private network namespace. Awaiting independent CI verification. |

## 状态定义

- `e2e_ci_status=passed`：独立攻击端通过真实网络入口完成预期路径，并精确取回当前 Flag。
- `e2e_ci_status=pending`：尚未建立当前统一标准下的专用完整 E2E。
- `e2e_ci_status=configured`：专用工作流已建立，尚未取得完整攻击链通过记录。
- `e2e_ci_status=failed`：最近一次当前 E2E 失败；需区分靶机缺陷与测试 harness 缺陷。
- `lab_ci_status`：历史 CI 分类，不代替当前统一 E2E 结果。

## 下一步

**当前处理：Union。** 已拆分为三道 Challenge，共用同一个 Lab 镜像与目标实例：UHC Qualifier（UNION SQLi）、Hidden Credentials（LOAD_FILE / SSH User）、Firewall Header（HTTP Header 命令注入 / sudo Root）。CI 版本化生成三枚 Flag，烘焙进镜像并同步三个 Challenge answer。单实例独立攻击端 E2E 已配置，等待完整运行通过。

Union 完成后进入 Django Debug XSS，再评估 WonderCMS、NodeBlog、Zipping、Soccer 和 Trick。每次只处理一台。

## 文档入口

- [靶机制作与 CI 操作规程](LAB_PRODUCTION_PLAYBOOK.md)：逐台执行、工程约束和会话交接。
- [Web 靶机课程设计](WEB_LAB_DESIGN.md)：知识分类、技能梯度和选题原则。
- [结构化靶机状态与 backlog](../catalog/web-curriculum.json)：唯一结构化状态来源。
- [技能分类表](../catalog/web-competencies.json)：技能 ID 和验收目标。
- `labs/<slug>/README.md` 与 `writeup.md`：各靶机实现说明与解题记录。
