# PG Pebbles — 内部复审记录

复审日期：2026-12-12  
复审基线：`main`，提交 `c21a8dde557f236577a4f6007303dac7129b81e5`  
复审分支：`review/pebbles`

## 1. 原题与公开资料对照

本 Lab 对应 OffSec Proving Grounds 的 Pebbles。原始 OffSec 镜像及私有首页源码不可用，因此不能声称当前容器是原题镜像或逐字复刻。当前实现使用真实历史软件组件重建可观察的业务和漏洞路径。

参考资料：

- Juan Nemiña，*Pebbles — Proving Grounds*：https://www.juannemina.com/writeups/pebbles-proving-grounds/
- The Open Door，*Pebbles — Proving Grounds Linux writeup*：https://theopendoor.jaimecarmena.es/en/pebbles.html
- HackIndex，*Pebbles Writeup — Proving Grounds*：https://hackindex.io/writeups/pebbles
- Exploit-DB 41239：https://www.exploit-db.com/exploits/41239
- Exploit-DB 1518：https://www.exploit-db.com/exploits/1518
- Ubuntu CVE-2016-10204：https://ubuntu.com/security/CVE-2016-10204

公开 Writeup 对各 HTTP 监听端口的 `/zm/` 可见性并不完全一致。Juan Nemiña 记录了 80 与 3305 上的 ZoneMinder，并将 8080 作为 Tomcat 页面；PR #137 所依据的其他原机观察则记录了 8080 上 Apache 指纹、Tomcat 首页和 `/zm/` 路由。当前重建保留 8080 的 Apache 反向代理、真实 Tomcat 首页和 `/zm/` 路由。此行为已由当前测试代码覆盖，但不能把所有公开 Writeup 的观察说成完全一致。

## 2. 真实组件与漏洞证据

### ZoneMinder 请求路由

上游 v1.29.0 的 `web/index.php` 根据请求中的 `request` 字段加载对应的 `ajax/<request>.php`。日志查询进入 `web/ajax/log.php`。

源码：

- https://github.com/ZoneMinder/zoneminder/blob/v1.29.0/web/index.php
- https://github.com/ZoneMinder/zoneminder/blob/v1.29.0/web/ajax/log.php

日志查询分支读取 POST 的 `limit`，再将它直接拼接到 `ORDER BY ... LIMIT` 语句。没有把输入约束为整数，因此可以通过 stacked queries 追加 SQL。该问题与 CVE-2016-10204 / Exploit-DB 41239 对应。

Dockerfile 固定安装 `zoneminder=1.29.0+dfsg-1ubuntu2`，并在构建时核对软件包版本及原始源码文件。当前攻击测试实际访问 `/zm/index.php`，没有为漏洞创建模拟路由。

### 文件写入与权限边界

当前 EntryPoint：

- 启动真实 MySQL 5.7 服务；
- 以容器 UID 0 启动 `mysqld`；
- 为 `zmuser@localhost` 授予全局 DBA 权限和 `GRANT OPTION`；
- 将 ZoneMinder 数据库连接配置为 `zmuser`；
- 允许 MySQL 文件操作，以复现原题的 SQLi → 文件写入路径。

需要明确区分数据库账户和操作系统进程：`zmuser` 是具有 DBA 权限的 MySQL 用户，不是 Linux root；UDF 的系统命令身份来自 `mysqld` 的进程 UID。

### UDF 复现边界

玩家路径需要从攻击端传输与目标 MySQL ABI/架构兼容的真实 UDF 共享库，再通过 SQLi 的 `LOAD_FILE` 和 `INTO DUMPFILE` 写入实际 `plugin_dir`，注册 UDF 并调用系统命令。

当前 E2E 的 `ttp_udf_probe.so` 是测试专用 UDF，由独立攻击端镜像针对目标 MySQL 5.7 头文件构建。它通过 MySQL UDF ABI 调用 `system()`，用于证明共享库可被加载且命令以 MySQL 进程身份执行。该测试库不包含在发布目标镜像中，也不应被描述成原题的 `raptor_udf2.so`。玩家可参考 Exploit-DB 1518 的 `raptor_udf2` 实现。

## 3. 当前实现结构

- Ubuntu 16.04 userspace。
- ZoneMinder `1.29.0+dfsg-1ubuntu2`。
- MySQL 5.7。
- Apache 2.4.18 / PHP 7.0。
- Java 8 / Tomcat 9.0.30。
- vsftpd / OpenSSH。
- 单个 Docker 目标容器；MySQL、AJP 和 Tomcat 后端监听仅限容器 loopback。
- 80 端口 Pebbles 登录页是独立行为重建；原始私有 HTML/CSS 不可用。
- 3305 提供 Apache 默认页面及真实 ZoneMinder；8080 由 Apache 提供 Tomcat 反向代理并保留 ZoneMinder 路由。

当前目标镜像不包含 CI UDF helper，不使用 privileged 容器、宿主机挂载、Docker Socket 或宿主机 root。

## 4. Challenge 决策

Pebbles 原题最终目标是读取 `/root/proof.txt`，没有依据再创造一个 User Flag。保留一份 Challenge：

- 显示名称：Camera Database
- slug：`camera-database`
- Category：Web Security
- Tags：SQLi
- Level：hard
- Lab：pebbles
- Flag：保留已发布的 0.1.0 版本，不轮换

此前的 `challenges/08-camera-database/pebbles.md` 显示名称实际为 `pebbles`，目录又带有被规范禁止的数字前缀。用户确认没有学习进度，因此本次将它安全迁移为 `challenges/camera-database/Camera Database.md`，并更新 Flag 生成器和 E2E 工作流中的路径。

为降低初学者在长攻击链中的认知负担，Challenge 加入七个按实际学习顺序排列的 Guided Mode Question：识别应用、确认版本、定位日志查询字段、理解 SQL 构造问题、确认 PHP 执行身份、识别 MySQL UDF 插件目录变量、确认 MySQL 服务进程身份。每道题均有独立 Hint；不加入无教学价值的端口数量题，也不增加虚构 Flag。

## 5. Flag 生命周期

现有版本 `0.1.0` 的 Manifest、`labs/pebbles/flags/root.txt`、镜像中的 `/root/proof.txt` 和 Challenge 的 Flag Quiz `quiz.answer` 使用同一个 Flag。本次不改变其值。

Flag 生成器只定位 `kind: flag` 的 Quiz 区块并更新其中的答案，不触碰七道 Question 的标准答案。E2E 工作流同样只校验 Flag Quiz 的答案与 Manifest 一致，并检查每道 Question 都有 prompt、answer 和 hint。

E2E 工作流只验证已经提交的版本产物，不在 CI 中生成临时 Flag、提交或推送文件。新版本 Flag 必须在 PR 阶段生成、同步和审查。

## 6. 验收证据与本次变更边界

历史完整攻击链：

- PR #81：HTTP-delivered UDF 单实例 E2E。历史运行：https://github.com/10010100111000/AttackBoxModule/actions/runs/46186287508
- 对应历史提交：`7f434102df963026847b19a05a4a215ef0b303a4`。

之后 PR #137（2026-12-02 合并）修改了 8080 的 Apache/Tomcat 路由，并将 `.github/workflows/pebbles-e2e.yml` 从 PR 自动触发改为仅手动触发。因此上述完整 E2E 不能单独证明 PR #137 之后的服务表面和完整利用链均已重新验收。

PR #137 的构建/健康检查、Web curriculum 检查及入口页面测试通过；这些检查不等于 SQLi → UDF → Root 的完整玩家路径。

本次复审恢复 PR E2E，并扩展独立攻击端检查，验证 80、3305、8080 的真实页面及 `/zm/` 路由，再完成 SQLi、PHP `www-data`、HTTP UDF 传输、插件目录安装和 MySQL UID 0 取旗。最终 CI 结果应在 PR 创建后补记；不得用历史运行冒充本次运行。

## 7. 本次文件边界

本次仅修改 Pebbles 相关内容：

- Challenge 文件迁移及 YAML 元数据补全；
- 增加七个循序渐进且各自带 Hint 的 Guided Mode Question；
- 新增 Challenge 专项中文 Writeup；
- 修正 Lab 级 Writeup；
- README 收敛为运行维护信息；
- 将原 `RECONSTRUCTION.md` 移入 `reports/pebbles/review.md`；
- 更新 Flag 生成器，使其只同步 Flag Quiz；
- 更新 E2E 检查，使其分别校验 Question 与 Flag；
- 恢复 PR E2E，移除 CI 自动提交权限；
- 扩展独立攻击端对 8080 服务及三个 `/zm/` 路由的检查。

没有修改靶机业务源码、Dockerfile、漏洞实现、Flag 值或其他 Lab。
