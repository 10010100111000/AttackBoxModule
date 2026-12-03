# HTB Chemistry — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境、入口与正常业务

Chemistry 是一台 HTB Linux / Easy 靶机。公开入口为 CIF Analyzer（TCP/5000）和 OpenSSH（TCP/22）。另有一个只监听目标本机回环地址的监控站点（TCP/8080），玩家不能直接从网络访问它。

TryToPwn 版本使用一个 Linux Docker 目标容器，内部运行 Flask、SQLite、pymatgen、aiohttp 和 OpenSSH。Flask 业务进程以 Linux 用户 `app`（UID 1001）运行；交互式 SSH 用户是 `rosa`（UID 1000）；监控站点由 Root 运行。

浏览器访问 `http://TARGET_IP:5000/`。正常业务包括注册、登录、退出、Dashboard、CIF 上传、结构查看和删除。上传只保存文件；真正的 CIF 解析发生在用户打开对应结构的 View 页面时。View 使用真实 `pymatgen.io.cif.CifParser.parse_structures()`，展示化学式、晶格参数、密度和原子分数坐标。

Flask 应用使用真实 SQLite 数据库 `/home/app/instance/database.db`。用户表保存 MD5 密码哈希；数据库中的其他用户记录不是 Linux 系统账户。监控服务的 aiohttp 静态路由映射到 `/assets/`，启用 `follow_symlinks=True`，并只监听 `127.0.0.1:8080`。

本版本的完整 Flask `app.py` 行为依据公开代码清单重建，未声称逐字节复刻原题私有仓库。具体版本、已知差异和引用来源见 `labs/chemistry/source-lock.json`。

## 参考资料

- [0xdf — HTB Chemistry](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html)
- [公开 Flask app.py 代码清单](https://wangw115.github.io/2025/01/07/HTB-Chemistry/)
- [pymatgen CVE-2024-23346 公告](https://github.com/advisories/GHSA-vgv8-5cpj-qj2f)
- [aiohttp CVE-2024-23334 公告](https://github.com/advisories/GHSA-5h86-8mv2-jq9f)
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：CIF Parser RCE、凭据恢复与 User Flag

### 从正常文件查看流程定位解析入口

注册普通 CIF Analyzer 账户并登录。Dashboard 提供 CIF 上传功能。上传请求只保存文件；真正的解析发生在打开结构的 View 页面时。因此要继续追踪文件保存后的消费路径，而不是只停留在上传接口。

### 利用 pymatgen CVE-2024-23346

CVE-2024-23346 位于 pymatgen 的磁性空间群转换字符串解析流程。恶意 CIF 中的 `_space_group_magn.transform_BNS_Pp_abc` 字段会进入 Jones-Faithful transformation 解析路径，其中攻击者可控内容被当作 Python 表达式求值。

通过正常上传流程保存恶意 CIF，再打开该结构的 View 页面即可触发受影响的解析路径。原题公开 PoC 的函数调用前保留了重要空格，例如 `__getattribute__ (`、`load_module (` 和 `system (`。pymatgen 会尝试补全隐式乘法；去掉这些空格可能改变表达式并导致利用失败。

成功触发后，命令以 Linux 用户 `app` 的权限执行。注意，解析器可能在表达式执行后因转换矩阵形状不匹配而继续报告解析失败；View 请求返回错误并不代表表达式没有执行。必须以独立攻击端收到的回连或受控命令结果确认 RCE。

### 读取真实 SQLite 数据库并恢复凭据

RCE 后读取应用实际使用的 SQLite 文件：

~~~text
/home/app/instance/database.db
~~~

检查 `user` 表中 `rosa` 的 `password` 字段，得到 MD5 哈希。将哈希复制到攻击端进行离线字典验证。本题恢复出的凭据为：

~~~text
username: rosa
password: unicorniosrosados
~~~

恢复凭据后，通过真实 OpenSSH 登录目标：

~~~sh
ssh rosa@TARGET_IP
id
whoami
cat /home/rosa/user.txt
~~~

User Flag 文件由 Root 拥有、组为 `rosa`，权限为 `0640`。应用账户 `app` 不属于 `rosa` 组，不能直接读取该文件。独立 E2E 通过 CIF 上传与解析触发真实 RCE、回传 SQLite 文件、离线验证哈希、SSH 登录 `rosa` 并读取准确的版本化 User Flag。

### 原理、根因与修复

问题不在于 CIF 文件扩展名，而在于不可信文件内容进入了具有代码执行语义的表达式解析路径。仅检查文件名、MIME 类型或扩展名无法修复该问题。

应升级到包含安全修复的 pymatgen 版本（2024.2.20 或更新版本），并避免对用户可控字符串使用 `eval`。如果业务必须处理磁性空间群转换，应使用严格的语法解析和允许列表，而不是执行 Python 表达式。

SQLite 中的 MD5 密码哈希也不适合存储登录凭据。应使用 Argon2id、scrypt 或合适参数的 bcrypt，并为 Web 账户和 Linux 账户使用不同密码，避免数据库泄露后直接形成 SSH 凭据复用。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：SSH 本地转发、aiohttp 路径遍历与 Root Flag

### 枚举内部服务

从 `rosa` 的 SSH 会话中枚举本机监听端口和进程，可以发现监控站点只监听 `127.0.0.1:8080`，且由 Root 运行。

原题的 OUTPUT owner 规则阻止 UID 1001（`app`）直接连接 TCP/8080；`rosa` 不受该规则影响。这个差异是本阶段的关键：8080 不是公开服务，不能从攻击端直接扫描访问。

### 使用 SSH 本地端口转发

在攻击端建立本地转发：

~~~sh
ssh -L 8080:127.0.0.1:8080 rosa@TARGET_IP
~~~

保持 SSH 会话运行后，访问 `http://127.0.0.1:8080/`。请求通过 SSH 会话由目标主机本地发起，能够访问内部监控站点，而目标的 8080 仍然只绑定回环地址。

### 利用 aiohttp CVE-2024-23334

监控站点使用 aiohttp 3.9.1。其静态资源路由将 `/assets/` 映射到静态目录，并启用了 `follow_symlinks=True`。受影响实现允许构造越出静态根目录的路径，从而读取目标文件系统中的其他文件。

使用保留原始 URL 路径的 HTTP 客户端请求路径遍历。curl 必须带 `--path-as-is`，避免客户端提前删除 `../`：

~~~sh
curl --path-as-is \
  http://127.0.0.1:8080/assets/../../../../root/.ssh/id_rsa
~~~

成功时，响应包含目标实际使用的 Root SSH 私钥。将返回内容保存到攻击端文件并限制权限：

~~~sh
chmod 600 root_id_rsa
ssh -i root_id_rsa root@TARGET_IP
id
cat /root/root.txt
~~~

独立 E2E 通过 `rosa` 的真实 SSH 登录建立本地转发，通过 aiohttp 静态路由读取目标实际的 Root SSH 私钥，再使用该私钥通过 OpenSSH 登录 Root，并读取与版本化发布答案完全一致的 Root Flag。

### 原理、根因与修复

CVE-2024-23334 的关键条件是受影响的 aiohttp 静态资源处理逻辑与 `follow_symlinks=True` 组合。静态资源目录本应是访问边界，但路径遍历使请求能够越过该目录。

应升级 aiohttp 至修复版本（3.9.2 或更新版本），不要对不可信静态目录启用 `follow_symlinks=True`，并确保静态目录之外的敏感文件不可被服务进程读取。监控服务也不应以 Root 身份运行；应使用专门的低权限账户，并只授予读取必要监控信息的权限。

Loopback 绑定和 OUTPUT owner 规则可以减少网络可达性，但它们不是路径遍历漏洞的修复。真正的修复必须消除不安全的静态路径解析，并降低服务权限。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 全链回顾

Chemistry 的两个阶段分别跨越不同的信任边界：

1. 用户上传的 CIF 在 View 页面被真实 pymatgen 解析，利用 CVE-2024-23346 从 Web 业务账户获得系统级代码执行。
2. 应用 SQLite 中的 MD5 凭据被恢复，利用密码复用通过 SSH 转为 `rosa` 用户。
3. `rosa` 通过 SSH 本地端口转发访问只监听 Loopback 的 Root 监控服务。
4. aiohttp 3.9.1 的静态路径遍历读取真实 Root SSH 私钥，最终获得 Root。

本 Lab 使用一个目标容器和两个版本化 Flag。普通注册、登录、CIF 上传、结构查看、用户间数据隔离、删除、服务身份、Loopback 防火墙边界、完整 CIF→RCE→SQLite→SSH→Root 攻击链、重启健康及 Flag 一致性均由独立 CI 验收。原题 Flask 源码未找到完整上游仓库；本实现按公开完整代码清单和监控服务源码片段重建，差异在 `source-lock.json` 中明确记录。
