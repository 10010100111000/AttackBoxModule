# HTB Chemistry — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境、入口与正常业务

Chemistry 是一台 HTB Linux / Easy 靶机。公开入口为 CIF Analyzer（TCP/5000）和 OpenSSH（TCP/22）。另有一个只监听目标本机回环地址的系统监控站点（TCP/8080）；它不是玩家可以直接扫描到的公开服务。

本 TryToPwn 版本使用一个 Linux Docker 目标容器，内部运行 Flask、SQLite、pymatgen、aiohttp 和 OpenSSH。攻击端由独立测试容器模拟，不属于发布镜像。目标容器启动时创建 `rosa`（UID 1000）和 `app`（UID 1001）两个 Linux 账户；Flask 业务进程以 `app` 身份运行，监控服务以 Root 身份运行。

浏览器访问：

~~~text
http://TARGET_IP:5000/
~~~

CIF Analyzer 的正常业务包括：

- 首页、注册、登录和退出。
- 注册成功后自动登录并进入 Dashboard。
- Dashboard 只列出当前账户上传的 CIF 结构。
- 上传 `.cif` 文件后，应用将其保存到 `/home/app/uploads/`，并在 SQLite 的 `structure` 表中创建记录。
- View 页面使用真实 `pymatgen.io.cif.CifParser.parse_structures()` 解析文件，展示化学式、晶格参数、密度和原子分数坐标。
- Delete 删除当前用户的结构记录和对应文件。

应用的 SQLite 数据库位于 `/home/app/instance/database.db`，用户表保存 MD5 密码哈希。数据库中的其他用户记录不是 Linux 系统账户；本题用于 SSH 凭据复用的系统账户是 `rosa`。

本题的完整 Flask `app.py` 行为依据公开代码清单重建，未声称逐字节复刻原题私有仓库。原题的监控站点则依据公开源码片段重建。具体版本、已知差异和引用来源见 `labs/chemistry/source-lock.json`。

## 两个关键组件与安全边界

1. CIF 解析链使用受影响版本的 pymatgen。CVE-2024-23346 位于磁性空间群转换字符串的解析流程中，攻击者控制的 CIF 数据最终进入 Python 表达式求值。
2. 内部监控站点使用 aiohttp 3.9.1，并通过 `add_static("/assets/", ..., follow_symlinks=True)` 提供静态文件。CVE-2024-23334 使特定静态资源路径能够越出静态目录。

Root 监控服务只绑定 `127.0.0.1:8080`。原题的 OUTPUT owner 规则阻止 UID 1001（`app`）直接访问 TCP/8080；`rosa` 不受该规则影响，可以通过 SSH 本地端口转发访问内部站点。

## 参考资料

- [0xdf — HTB Chemistry](https://0xdf.gitlab.io/2025/03/08/htb-chemistry.html)
- [公开 Flask app.py 代码清单](https://wangw115.github.io/2025/01/07/HTB-Chemistry/)
- [pymatgen CVE-2024-23346 公告](https://github.com/advisories/GHSA-vgv8-5cpj-qj2f)
- [aiohttp CVE-2024-23334 公告](https://github.com/advisories/GHSA-5h86-8mv2-jq9f)
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：CIF Parser RCE、凭据恢复与 User Flag

### 从正常文件查看流程定位解析入口

先注册一个普通 CIF Analyzer 账户并登录。Dashboard 提供 CIF 上传功能。上传本身只保存文件；真正的解析发生在打开该结构的 View 页面时。

因此，检查文件上传功能时不能只停留在 POST 请求。需要继续跟踪保存后的文件如何被业务代码消费，以及哪个页面会调用解析器。

### 利用 pymatgen CVE-2024-23346

CVE-2024-23346 的问题在于 pymatgen 解析磁性 CIF 中的 Jones-Faithful transformation 字符串时，会对攻击者可控的内容执行 Python 表达式求值。构造包含 `_space_group_magn.transform_BNS_Pp_abc` 字段的 CIF，并通过正常上传流程保存，再打开对应的 View 页面，就会进入受影响的解析路径。

原题公开 PoC 的函数调用前保留了重要空格，例如 `__getattribute__ (`、`load_module (` 和 `system (`。pymatgen 会尝试对转换字符串补全隐式乘法；去掉这些空格可能改变表达式并导致利用失败。

成功触发后，命令以 Linux 用户 `app` 的权限执行。这里的立足点是应用系统账户，而不是 Flask 注册用户，也不是 `rosa`。

验证时应从独立攻击端观察回连结果，并确认执行身份为 `app`。解析器可能在执行表达式后因转换矩阵形状不匹配而继续报告解析失败，View 请求返回错误并不代表表达式没有执行；必须以实际回连或受控命令结果作为 RCE 证据。

### 读取真实 SQLite 数据库并恢复凭据

RCE 后读取应用实际使用的数据库：

~~~text
/home/app/instance/database.db
~~~

该文件包含 `user` 表。检查 `rosa` 对应记录的 `password` 字段，可以看到 MD5 哈希。将哈希复制到攻击端进行离线字典验证；本题的恢复结果为：

~~~text
username: rosa
password: unicorniosrosados
~~~

这里读取的是 Flask 应用真实使用的 SQLite 数据库，而不是专门为 CI 创建的 Flag 数据库。恢复凭据后，通过真实 OpenSSH 登录目标：

~~~sh
ssh rosa@TARGET_IP
~~~

验证账户身份并读取 User Flag：

~~~sh
id
whoami
cat /home/rosa/user.txt
~~~

User Flag 文件由 Root 拥有、组为 `rosa`，权限为 `0640`。应用账户 `app` 不属于 `rosa` 组，不能直接读取该文件。独立 E2E 通过 CIF 上传与解析触发真实 RCE、回传 SQLite 文件、离线验证哈希、SSH 登录 `rosa` 并读取准确的版本化 User Flag。

### 原理、根因与修复

问题不在于 CIF 文件扩展名，而在于不可信文件内容进入了具有代码执行语义的表达式解析路径。仅检查文件名、MIME 类型或扩展名无法修复该问题。

修复应升级到包含安全修复的 pymatgen 版本（2024.2.20 或更新版本），并避免对用户可控字符串使用 `eval`。如果业务必须处理磁性空间群转换，应使用严格的语法解析和允许列表，而不是执行 Python 表达式。

SQLite 中的 MD5 密码哈希也不适合存储登录凭据。应使用 Argon2id、scrypt 或合适参数的 bcrypt，并为 Web 账户和 Linux 账户使用不同的密码。即使应用数据库泄露，也不应允许一个弱密码恢复结果直接变成 SSH 登录凭据。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：SSH 本地转发、aiohttp 路径遍历与 Root Flag

### 枚举内部服务

从 `rosa` 的 SSH 会话中枚举本机监听端口和进程。可以发现监控站点只监听：

~~~text
127.0.0.1:8080
~~~

该服务由 Root 运行。应用账户 `app` 被 OUTPUT owner 规则阻止直接连接 TCP/8080；`rosa` 可以访问。这个差异是本阶段的关键：不要尝试把 8080 当成公开端口访问，也不要将内部服务改成监听所有网卡。

### 使用 SSH 本地端口转发

在攻击端建立本地转发：

~~~sh
ssh -L 8080:127.0.0.1:8080 rosa@TARGET_IP
~~~

保持 SSH 会话运行后，在攻击端浏览器或终端访问：

~~~text
http://127.0.0.1:8080/
~~~

此时请求由 SSH 服务端从目标主机本地发起，能够访问 Root 监控服务。目标的 8080 仍然只绑定回环地址，没有被公开暴露。

### 利用 aiohttp CVE-2024-23334

监控站点使用 aiohttp 3.9.1。其静态资源路由将 `/assets/` 映射到静态目录，并启用了 `follow_symlinks=True`。受影响实现允许构造越出静态根目录的路径，从而读取目标文件系统上的其他文件。

使用保留原始路径的 HTTP 客户端请求静态资源路径遍历。测试时必须避免客户端提前规范化 `../`；例如 curl 使用 `--path-as-is`：

~~~sh
curl --path-as-is \
  http://127.0.0.1:8080/assets/../../../root/.ssh/id_rsa
~~~

成功时，响应包含目标实际使用的 Root SSH 私钥。将返回内容保存到攻击端文件并限制权限：

~~~sh
chmod 600 root_id_rsa
~~~

随后使用该私钥登录同一台目标主机：

~~~sh
ssh -i root_id_rsa root@TARGET_IP
~~~

验证身份并读取 Root Flag：

~~~sh
id
cat /root/root.txt
~~~

独立 E2E 使用 `rosa` 的真实 SSH 登录建立本地转发，通过 aiohttp 静态路由读取目标实际的 Root SSH 私钥，再使用该私钥通过 OpenSSH 登录 Root，并读取与版本化发布答案完全一致的 Root Flag。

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
