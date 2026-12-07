# Principal — Full-chain Access Review

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

Principal 是一台以身份信任错误为主线的 Linux 靶机。外部提供员工管理门户（HTTP/8080）和 OpenSSH（TCP/22）。门户使用真实的 `org.pac4j:pac4j-jwt` 6.0.3；主机侧运行真实 OpenSSH、Linux 用户/组和 SSH User Certificate Authority。

当前实现是基于公开行为和 Writeup 的独立重建，不声称恢复了 HTB 未公开的原始应用源码。Java/Spring Boot 门户负责重建正常业务和易受攻击的认证集成；JWT 漏洞由上游 pac4j-jwt 组件触发；SSH 密码认证、CA 私钥读取和证书登录均由真实 OpenSSH 与系统权限执行。

本 Lab 有三个独立 Flag 阶段：Web 管理员访问、`svc-deploy` SSH 立足点、SSH CA 证书 root。Flag 数量反映真实教学边界，不作为攻击链阶段数量上限。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## Web Flag：利用 JWE-wrapped JSON Claims 绕过管理员认证

### 侦察与发现

访问门户首页、登录页和静态 JavaScript。登录页引用的应用脚本会指出 `/api/auth/jwks`，响应头会暴露 `pac4j-jwt/6.0.3`。请求 JWKS 可以取得 RSA 公钥。公开加密公钥本身不是漏洞；它是后续构造 JWE 的必要材料。

普通员工登录后可以访问仪表板和个人资料，但访问 `GET /api/settings` 会收到 403。管理员审计记录因此成为明确的访问控制目标。

### 构造原版 Token 结构

这里应按已验证的 CVE-2026-29000 复现结构构造 JWE：外层 JWE 解密后的明文是 JSON Claims Object，而不是一个嵌套的紧凑 PlainJWT。

1. 内层 JWT 使用 `alg: none`，Claims 包含 `sub=admin`、`role=ROLE_ADMIN`、`iss=principal-platform`、`iat` 和 `exp`。
2. 内层 JWT 是三段式紧凑序列化，最后一段签名为空：`base64url(header).base64url(payload).`。
3. 把完整 PlainJWT 字符串作为外层 JWE 的明文。
4. 使用 JWKS 中的 RSA 公钥，外层 JWE 使用 `RSA-OAEP-256` 与 `A256GCM`。按原版 PoC，仅需保护头中的 `alg` 和 `enc`；不要额外假设 `cty` 或 `kid` 必须存在。正常门户登录签发的 JWE 则使用 `A128GCM`。

受影响的 pac4j `JwtAuthenticator` 解密 JWE 后，将 JSON Claims 交给 Profile 创建逻辑，却没有要求这些 Claims 来自经过有效签名验证的 JWS。应用随后把攻击者提供的身份和角色声明映射为管理员 Profile。

### 取得 Flag

成功后，普通的 `GET /api/settings` 返回身份安全审计记录，其中包含 Web Flag。此阶段只证明应用管理员身份边界被绕过，不代表已经取得操作系统 Shell。

同一个 raw-claims JWE 测试还会在 pac4j-jwt 6.3.3 修复对照构建中重放；修复版本必须拒绝该令牌。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## User Flag：从管理员配置发现 SSH 凭据复用

### 枚举员工与服务账户

取得管理员 API 访问权后，查询 `GET /api/users`。员工目录包含 `svc-deploy` 服务账户，其部门为 DevOps，备注说明它用于自动化部署和 SSH certificate authentication。这是应用身份与主机账户之间的线索。

继续检查管理员专属的 `GET /api/settings`。安全配置中包含 `encryptionKey`，基础设施配置还记录了 SSH CA 路径 `/opt/principal/ssh/`。这个字段名看起来像应用密钥，但在该环境中同一个值也被复用为 `svc-deploy` 的系统密码。

### 验证凭据复用并取得 User Flag

原版路径先从员工目录收集用户名，再使用 Hydra 将 encryptionKey 作为单一候选密码对 SSH 服务进行密码喷洒，命中 svc-deploy。E2E 不执行暴力破解，而是直接验证该真实凭据能否建立 SSH 会话。

使用命中的凭据通过 TCP/22 登录真实 OpenSSH：

```bash
$ ssh svc-deploy@<靶机IP>
svc-deploy@principal:~$ id
uid=1001(svc-deploy) gid=... groups=...,deployers
svc-deploy@principal:~$ cat /home/svc-deploy/user.txt
TTP{...}
```

密码包含美元符号。若在本地 Shell 中通过命令行传递，必须正确引用，避免变量或特殊字符展开。不要把 SSH 密码与 JWT/JWE 的 RSA 公钥材料混为一谈：这里利用的是管理员 API 泄露的配置值与系统账户之间的密码复用。

本阶段的边界是取得普通 Linux 用户 `svc-deploy`，尚未取得 root。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## Root Flag：滥用 deployers 组可读的 SSH CA 私钥

### 枚举组权限和 SSH 配置

在 `svc-deploy` 会话中执行：

```bash
svc-deploy@principal:~$ id
svc-deploy@principal:~$ find / -xdev -group deployers -ls 2>/dev/null
```

账户属于 `deployers` 组。该组可以读取：

- `/etc/ssh/sshd_config.d/60-principal.conf`
- `/opt/principal/ssh/README.txt`
- `/opt/principal/ssh/ca`

SSH CA 本身为 RSA 4096-bit，README 记录其自动化签发用途。SSH 配置使用 `TrustedUserCAKeys /opt/principal/ssh/ca.pub` 信任用户证书签发 CA。root 登录策略为 `PermitRootLogin prohibit-password`：它禁止 root 密码登录，但允许公钥/证书认证。配置没有设置 `AuthorizedPrincipalsFile`，因此 sshd 会按证书 principal 与目标账户名进行匹配，没有额外的 principal allowlist。

### 签发 root 用户证书

`deployers` 组可以读取 CA 私钥，这等价于可以为受信任 SSH 主机签发任意用户证书。把 CA 私钥复制到攻击机后，生成一对临时 Ed25519 用户密钥（CA 本身为 RSA 4096-bit），并签发 principal 为 `root` 的证书：

```bash
$ ssh-keygen -t ed25519 -f /tmp/id_root -N ''
$ ssh-keygen -s /tmp/ca -I principal-lab -n root -V +1h /tmp/id_root.pub
$ ssh -i /tmp/id_root -o CertificateFile=/tmp/id_root-cert.pub root@<靶机IP>
root@principal:~# id
uid=0(root) gid=0(root)
root@principal:~# cat /root/root.txt
TTP{...}
```

证书由目标实际信任的 CA 签发，SSH 登录由真实 sshd 完成；没有模拟认证接口或直接返回 Root Flag 的 Web 路由。

### 根因与修复

SSH CA 私钥必须仅由受控签发服务或 root 读取。将 CA 私钥交给普通部署组，会把该组成员提升为可签发任意账户证书的身份管理员。应收紧私钥文件和父目录权限，将签发操作隔离到专用服务，并配置 `AuthorizedPrincipalsFile` 或等效 principal 白名单，明确限制每个账户允许的证书身份。
<!-- TTP-WRITEUP:STAGE:END root-flag -->
