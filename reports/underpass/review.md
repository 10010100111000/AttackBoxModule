# Underpass 后审查记录

## 审查范围与分支

- Lab：underpass
- 首次引入实现：2026-12-02，commit \`e4e52034e9420f7f65864fa3e3ab8df114123ab2\`。
- 审查分支：\`review/underpass\`，从当前 main 创建。
- 相关开放 PR：[#212](https://github.com/10010100111000/AttackBoxModule/pull/212) 涉及 Race、Dog、Underpass 三台 Lab 的业务流程；Underpass 相关变更只涉及 README，未把该多 Lab 分支作为本次审查分支，也未修改其未合并工作。
- 当前审查仅涉及 Underpass 的实现、Challenge、Writeup、Flag 同步和玩家侧验收。

## Source First：真实实现与原题核对

### 上游 daloRADIUS

- Dockerfile 从 Ubuntu 22.04 构建，固定检出 \`lirantal/daloradius@2777cb880aa738d0efcc6d4c0b1d6483cdcede6a\`。
- 上游 \`app/common/includes/version.php\` 明确声明版本为 **2.2 beta**，日期为 2024-07-03。
- 上游 \`contrib/db/mariadb-daloradius.sql\` 的 operators 初始化数据包含 \`administrator / radius\`，对应 SQL 第 10187 行。
- Apache 提供真实上游 Operator 与 Subscriber 页面；登录、用户列表和原生 CRUD 均通过 HTTP 表单访问 MariaDB，不是自制模拟页面。

### SNMP、RADIUS 与 SSH

- Net-SNMP 监听 UDP/161，community string 为 \`public\`。
- 本轮将 \`sysName\` 恢复为原题线索风格：\`UnDerPass.internal is the only daloRADIUS server in the basin!\`。这让玩家能从真实 SNMP 系统信息推断应调查 daloRADIUS，而不是由题面直接给出后台入口。
- 初始化脚本在真实 RADIUS 数据库中写入 \`svcMosh\` 的 \`MD5-Password\` 记录，摘要为 \`412DD4759978ACFCC81DEAB01B382403\`；Dockerfile 将 Linux \`svcMosh\` 账户口令设为 \`underwaterfriends\`。已用 MD5 计算核对两者匹配。
- 该用户通过 OpenSSH/TCP 22 登录。用户名大小写敏感。

### Mosh 本地提权

- sudoers 规则为 \`svcMosh ALL=(ALL) NOPASSWD: /usr/bin/mosh-server\`。
- 真实 Mosh 服务端可通过 sudo 以 root 身份启动；客户端通过 UDP 会话密钥连接到 root 终端。
- 当前 TTP 容器将 Mosh UDP 端口固定为 60002，便于隔离网络中的自动化验收；原题使用动态高位 UDP 端口。

### 与原题的差异

- 原题公开参考：[0xdf — HTB: UnderPass](https://0xdf.gitlab.io/2025/05/10/htb-underpass.html)。
- 当前镜像复用了准确固定版本的 daloRADIUS 2.2 beta 与原生数据库管理界面；宿主机与 SNMP/Flag/Mosh 运行配置为 TTP 重建。
- 当前镜像不启动 FreeRADIUS NAS 认证守护进程。因此已验证的是真实 daloRADIUS 管理应用、RADIUS 记录、SSH 和 Mosh 权限链，不是完整生产 RADIUS/NAS 部署。

## 原有 Challenge 的问题

1. 三道 Challenge 均缺少 \`category\` 和 \`tags\`。
2. 三道 Challenge 均缺少同目录玩家可见 \`writeup.md\`。
3. Mosh 专项题把已获得普通用户权限作为前置条件，不能从靶机初始状态独立开始。
4. SNMP 专项题和 Mosh 专项题在正文中解释了与综合题共用主机/Flag 的关系，属于玩家内容中的内部拆题说明。
5. 显示文件名过于泛化：\`snmp.md\` 与 \`mosh.md\` 不具备足够辨识度。
6. 原 Flag 生成器用正则替换 Challenge 文件中的所有 \`answer\` 行。增加 Guided Mode Question 后，会把 Question 的答案也覆盖成 Flag。
7. 原 E2E 只在已知 SSH foothold 上分别验证 User 与 Root Flag 读取，没有重放 SNMP 发现、daloRADIUS Operator 登录、离线哈希恢复和 SSH 凭据获取，因此不能证明完整初始状态路径。

## 本轮修订

- 三道 Challenge 补齐 YAML 元数据和客观 Guided Mode Question/Hint。
- 重写 SNMP 与 Mosh 专项题面，删除跨 Challenge 关系说明；Mosh 专项题改为从初始状态开始。
- 将显示文件名改为 \`SNMP Service Discovery.md\` 和 \`Operations Terminal.md\`。
- 为三道 Challenge 各自新增中文 \`writeup.md\`，包含从初始状态开始的命令、请求、关键输出、Flag 获取和根因/修复解释。
- 恢复 SNMP \`sysName\` 中的 daloRADIUS 业务线索。
- 重写 Flag 生成器：只更新 \`kind: flag\` Quiz，保留 \`kind: question\` 答案；同步三个新 Challenge 路径。
- 新增 Flag 同步回归测试。
- 新增网络侧玩家路径测试：从 SNMPv2c 开始，发现 daloRADIUS、通过原生 Operator 表单登录、提取 svcMosh 哈希、离线 MD5 字典恢复、SSH 登录，并按当前 Challenge 目标读取 User Flag 或建立 Mosh root 会话。
- 新 E2E 对 User-only、Root-only 和综合路径分别启动全新目标实例；攻击端为 UID 65534，不使用 \`docker exec\` 读取 Flag，不修改目标文件。

## 自动化验收

CI 结果待本分支工作流完成后补录。合并门槛：
- Flag 生成器单元测试与 Manifest/Flag Quiz 一致性。
- Docker 目标和非特权玩家镜像构建。
- 原生 daloRADIUS Operator 登录与实际 HTTP 用户 CRUD。
- SNMP-only Challenge：全新实例 → SNMP → daloRADIUS → 哈希恢复 → SSH → 精确 User Flag。
- Mosh Challenge：全新实例 → 同样的初始访问路径 → SSH → sudo Mosh UDP → UID 0 → 精确 Root Flag；不读取或依赖 User Flag。
- 综合 Challenge：另一全新实例中取得两枚精确 Flag。

## 已知限制

- 没有 FreeRADIUS NAS 认证守护进程；不声称已验证 NAS 认证、实时 accounting、billing 交易、运营商管理和完整 Subscriber Portal 工作流。
- CI 使用小型固定字典验证真实 MD5 摘要可被离线恢复；玩家 Writeup 使用常见 RockYou 字典示例。
- Mosh 端口固定为 UDP 60002 是容器测试适配，不是对原题动态端口行为的逐字节复刻。
- Worker 部署不属于本次 Lab 审查范围。
