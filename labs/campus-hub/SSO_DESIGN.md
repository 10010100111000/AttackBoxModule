# CampusHub SSO 设计与漏洞研究

**版本：** 1.0  
**日期：** 2026-12-06  
**状态：** 设计基线已确定；SSO 0.1 服务端流程已实现并通过 CI，SSO 漏洞 Challenge 尚未实现  
**目标：** 将当前单一登录会话演进为轻量 Campus Identity Provider（Campus IDP）+ 多个 Service Provider（SP）的单点登录教学环境。

## 1. 设计决定

CampusHub 将引入一个自建的轻量 SSO：

- **Campus IDP：** 统一身份认证中心，负责学生、教师、维修人员、服务台和管理员的认证。
- **Academic SP：** 教务系统，包含选课、考试、成绩、教师工作台。
- **Finance SP：** 财务与校园生活系统，包含校园卡、商城、订单和支付记录。
- **Housing SP：** 宿舍与后勤系统，包含设备档案、报修和维修工单。
- **Admin / Support SP：** 管理后台与信息化服务台，使用独立的应用会话和权限范围。

用户只在 Campus IDP 登录一次。访问其他 SP 时，SP 将浏览器带回 IDP；如果 IDP 会话仍有效，IDP 无需再次询问密码，就向目标 SP 签发该应用专属的授权票据。每个 SP 都有自己的本地会话。

### 1.1 为什么不只使用现有的共享 PHP Session

当前 0.2.0 所有页面都读取同一个 `CAMPUSIDPSESSID` 和 `campus_user_id`。这实现了“一个网站登录一次”，但没有真正表现出 IdP 与多个 RP/SP 的信任边界。

SSO 改造后：

- `CAMPUSIDPSESSID` 代表 Campus IDP 的中心登录会话；
- 每个 SP 使用不同的本地会话 Cookie，例如 `CAMPUSSP_ACADEMIC`、`CAMPUSSP_FINANCE`；
- SP 必须根据自己的 `client_id` 验证本地会话，不能仅因浏览器带有 IDP Cookie 就认为已经登录；
- IDP 与 SP 之间通过短时、单次使用的授权码交换身份；
- 跨 SP 登录依赖有效的中心 IDP 会话，不再依赖所有模块直接读取同一个 PHP Session 用户 ID。

**当前 SSO 0.1 的实现边界：** 这些 SP 暂时是同一 PHP + SQLite + 单容器中的逻辑应用边界。独立 Cookie 和独立服务端会话已验证，但它还没有证明不同进程、不同语言和不同 Origin 之间的真实 SSO。\n\n**长期目标：** Campus IDP 与 Academic、Finance、Housing、Library 等 SP 可以是独立部署的轻量应用；SP 可分别使用 PHP、Python 或 Node.js。它们通过明确的跨 Origin 身份协议协作，不直接共享 PHP Session 或互相读取数据库。不要把 SSO 0.1 的内部流程代码直接复制到各语言中。

### 2.1 当前实现状态（SSO 0.1）

- IDP Cookie：`CAMPUSIDPSESSID`。
- SP Cookie：`CAMPUSSP_ACADEMIC`、`CAMPUSSP_FINANCE`、`CAMPUSSP_HOUSING`、`CAMPUSSP_SUPPORT`、`CAMPUSSP_ADMIN`。
- SP 客户端注册记录存放在 `sso_clients`；回调 URI 由 `CAMPUS_SSO_PUBLIC_ORIGIN` 和固定 SP 路径生成，启动时同步到注册表。
- IDP 与 SP 会话在数据库中存储 SHA-256 Session ID 哈希；中心会话有效期 8 小时，SP 会话有效期 8 小时。
- 授权码使用随机不透明值，数据库只保存哈希；有效期 60 秒；兑换时通过条件 UPDATE 原子标记 consumed。
- PKCE 仅允许 S256；State 存储在发起登录的 SP PHP Session；Nonce 以哈希存入授权码记录并在回调验证。
- Callback 兑换同时验证 client_id、完整 redirect_uri、code_challenge、nonce、授权码未消费状态和关联 IDP Session。
- SP Local Logout 撤销单个 SP Session；IDP Global Logout 撤销 IDP Session 及所有关联 SP Session。
- CI：<https://github.com/10010100111000/AttackBoxModule/actions/runs/47573119422>。

**实现限制：** 所有逻辑 SP 仍运行在同一个 PHP 应用、同一个 SQLite 数据库和同一个 Docker 容器内。它们有独立 Cookie 和服务端会话，但不是独立网络 Origin。授权码兑换也在同一应用内部完成，不能将其描述成生产级 OAuth/OIDC Provider 与 Client 的安全边界。

### 1.2 跨技术栈 SSO 的下一阶段

当 SP 拆成独立进程/Origin 后，优先采用标准 OpenID Connect Authorization Code Flow + PKCE，并使用成熟 Provider/Client 库。保持 IDP 轻量、自托管，不要求部署完整 Keycloak/IAM 平台。

建议测试域名：
- `idp.ttp.test`
- `academic.ttp.test`
- `finance.ttp.test`
- `library.ttp.test`
- `housing.ttp.test`

跨技术栈验收必须覆盖：
- PHP、Python、Node.js SP 分别完成登录和本地会话创建；
- 不同 Origin 下 Cookie Domain、SameSite、Secure、回调地址和反向代理头行为；
- 各 SP 不能互换本地 Session，也不能接受签发给其他 Client 的票据；
- IDP Global Logout 能使所有已登记 SP 的本地会话失效；
- 不同语言 Client 对 issuer、audience、nonce、state、PKCE、过期时间和签名算法的验证一致；
- 故意漏洞版本与安全对照版本均有真实浏览器/HTTP E2E。

若选择保留自建简化协议作为教学对象，必须明确标注其非标准性质和边界，不得将其描述为 OIDC 合规实现。\n\n## 2. 协议范围：教学用轻量授权码流程

采用一个**教学用的 Campus SSO Authorization Code Flow**：

- 使用随机、不透明的授权码（authorization code），服务端只存哈希；
- 使用 `client_id`、预注册回调地址、`state`、`nonce` 和 PKCE S256；
- 授权码短时有效、绑定一个 SP、一个回调地址和一次登录请求；
- 回调后兑换成该 SP 自己的随机本地会话；
- 角色/业务权限由 SP 根据已验证身份和自己的授权规则决定。

**明确边界：这不是 OAuth 2.0 或 OpenID Connect 的合规实现，也不应被部署为生产身份系统。** 它只是用尽可能少的组件呈现 IdP、RP、授权码、回调、Audience、State、Nonce、PKCE、会话和登出之间的安全关系。真实生产 SSO 应采用成熟的 OpenID Connect Provider / Client 实现与经过审计的库，不应自行设计协议。

选择授权码而不是把用户身份、角色或长期 Token 直接放在 URL 中，是为了让学生能够看清浏览器前通道和服务端票据交换的边界。

## 3. 正常登录流程

```mermaid
sequenceDiagram
    autonumber
    actor U as 学生/教师
    participant SP as 业务应用 SP
    participant IDP as Campus IDP
    participant DB as SQLite

    U->>SP: 访问教务/财务/后勤应用
    SP->>SP: 生成 state、nonce、PKCE verifier
    SP->>DB: 保存本次登录请求与浏览器绑定
    SP-->>U: 302 到 Campus IDP /authorize
    U->>IDP: 携带 client_id、redirect_uri、state
    IDP->>IDP: 检查 IDP 登录会话
    alt 未登录
        IDP-->>U: 显示统一身份认证页面
        U->>IDP: 提交学号/账号和密码
        IDP->>DB: 验证账号并建立中心会话
    else 已登录
        IDP->>IDP: 复用中心会话
    end
    IDP->>DB: 创建绑定 client 的短时授权码
    IDP-->>U: 302 到该 SP 的固定回调地址
    U->>SP: code + state
    SP->>DB: 校验 state、client、redirect_uri、nonce、PKCE
    SP->>DB: 原子消费授权码，创建 SP 本地会话
    SP-->>U: 设置 SP 专属 Cookie，进入应用
```

### 3.1 正常业务约束

1. IDP 只接受客户端注册表中的 `client_id`。
2. 回调地址必须与该客户端登记的完整 URI 精确匹配，不接受前缀匹配、通配符或任意外部 URL。
3. `state` 必须随机、一次性，并绑定发起请求的浏览器会话。
4. `nonce` 必须按每次认证请求生成，并在返回的身份断言中验证。
5. PKCE 使用 `S256`；授权码必须绑定 challenge，兑换时验证 verifier。
6. 授权码绑定 `client_id`、`redirect_uri`、IDP session、`nonce`、PKCE challenge 和有效期。
7. 授权码只能成功兑换一次；并发兑换只能有一个成功。
8. SP 必须验证授权码的受众/客户端身份，不能把给 Academic SP 的码用于 Finance SP。
9. SP 本地会话必须使用独立、高熵、不可预测的随机 Cookie；数据库只保存哈希。
10. IDP Session、SP Session 和授权码分别设置生命周期，不能把授权码有效期当作用户会话有效期。
11. 用户全局角色变化后，SP 不应无限期信任旧角色快照；敏感权限必须重新检查或通过可撤销会话/短时断言更新。
12. 登出应明确区分当前 SP 本地登出、IDP 全局登出和其他 SP 会话撤销。

## 4. 逻辑应用边界与页面映射

| SP / 应用 | 现有业务页面 | 主要身份/授权责任 |
|---|---|---|
| Academic | courses、course、exams、grades、teacher | 学生、任课教师、课程助教；课程级能力不能自动变成全局角色 |
| Finance | card、shop、cart、orders、order_detail | 学生身份、钱包所有权、订单归属、财务权限 |
| Housing | repairs、repair_detail | 学生设备所有权、维修人员工单范围 |
| Support | support_lookup | 服务台全局权限、课程范围和目标用户信息 |
| Admin | admin | 管理员全局能力、审计和角色管理 |
| Campus IDP | login、register、activate、account、apps | 账号认证、激活、身份属性、中心会话、应用注册表 |

现有统一身份认证漏洞（注册响应泄露激活密钥、未激活账号登录）继续保留为 IDP 认证生命周期漏洞。新增 SSO Challenge 则关注认证完成后，IDP 与不同 SP 之间如何传递和验证身份。

## 5. 计划引入的 SSO 漏洞场景

这些是有意设计的教学缺陷，不是正常协议要求。优先让每个 SP 有一个清晰的业务背景，避免把所有错误堆在一个授权端点中。

| 优先级 | Challenge 候选 | 根因 | 真实影响 | 教学要点 |
|---|---|---|---|---|
| P1 | Login CSRF / State Binding Failure | SP 未将 `state` 与发起登录的浏览器会话绑定，或回调忽略 state | 受害者浏览器被绑定到攻击者控制的身份，后续业务数据落到错误账户 | OAuth CSRF、state、PKCE、浏览器会话绑定 |
| P1 | Concurrent Authorization Code Redemption | 授权码使用 find-then-delete，消费不是原子操作 | 两个并发请求使用同一 code，各自建立 SP 会话/签发凭据 | 原子消费、TOCTOU、并发回归测试 |
| P1 | Cross-SP Authorization Code Misbinding | SP 未验证授权码的 client_id / redirect_uri / audience | 给教务系统签发的身份票据被用于登录财务或管理应用 | Client Binding、Audience、回调上下文 |
| P1 | Incomplete Global Logout | IDP 结束中心会话，但某个 SP 没有撤销本地会话 | 用户看到“已退出”，但其他应用仍保留可用会话 | IDP Session、RP Session、Front/Back-Channel Logout、会话撤销 |
| P2 | Login CSRF / State Binding Failure | SP 未将 state 与发起登录的浏览器会话绑定 | 受害者浏览器被登录到攻击者控制的账号 | OAuth CSRF、state、PKCE、浏览器会话绑定 |
| P2 | Post-Logout Redirect Open Redirect | IDP 对 post_logout_redirect_uri 使用前缀/通配符匹配，或忽略禁用客户端 | 用户退出后被重定向到非信任站点 | 登出回调 allowlist、Client 状态、URI 精确匹配 |
| P2 | Session Fixation / Session ID Reuse | 登录前后不轮换 Session ID，或登出后错误复用会话标识 | 同一浏览器切换用户时继承旧身份会话 | Session Rotation、Cookie 生命周期、注销清理 |
| P2 | Stale Role / Claim Trust | SP 长期信任登录时复制的角色快照，中心身份变更没有传播 | 用户被降权/禁用后，旧 SP 会话仍保留旧权限 | 身份与授权分离、角色映射、会话撤销和权限刷新 |
| P2 | Unsafe Account Linking | 通过未经验证的邮箱自动合并本地账号和中心账号 | 攻击者抢占账号关联或把身份绑定到错误账户 | `sub` 稳定标识、邮箱验证、账号绑定确认 |
| P3 | Weak Reauthentication / Step-up | 高风险财务或管理员操作只检查普通 SSO 登录，没有要求新鲜认证 | 旧会话可直接执行敏感操作 | `auth_time`、MFA、Step-up Authentication、交易授权 |

### 5.1 与现有漏洞的区别

- 现有“统一身份认证” Challenge：注册/激活阶段泄露激活材料，属于账户生命周期与认证入口缺陷。
- 新增 Login CSRF：攻击者控制一次登录响应，把受害者浏览器绑定到攻击者身份；不是密码重置或账号接管。
- 新增 Code Replay：授权码的生命周期/一次性使用缺陷；不是现有饭卡余额旧快照竞态。
- 新增 Audience Mix-up：身份断言跨应用使用；不是普通页面 IDOR。
- 新增 SLO：中心会话与各 SP 本地会话状态不一致；不是普通退出按钮缺陷。

**真实来源和改编规则：** 见 [SSO_VULNERABILITY_RESEARCH.md](SSO_VULNERABILITY_RESEARCH.md)。该文档区分真实 CVE/补丁证据、标准要求和 CampusHub 的教学改编。\n\n## 6. 数据模型建议

在 SQLite 中新增下列表；每个新 Challenge 只增加必要字段，避免先造一个庞大的 IAM 平台。

| 表 | 主要字段 | 目的 |
|---|---|---|
| sso_clients | client_id、display_name、redirect_uri、post_logout_redirect_uri、active、role_scope | SP 静态注册和精确回调配置 |
| sso_idp_sessions | id、user_id、session_hash、created_at、expires_at、revoked_at | 中心 IDP 登录会话 |
| sso_auth_requests | id、client_id、state_hash、nonce_hash、code_challenge、redirect_uri、browser_binding、expires_at、consumed_at | 每次 SP 登录请求及浏览器绑定 |
| sso_authorization_codes | id、code_hash、user_id、client_id、redirect_uri、nonce_hash、code_challenge、idp_session_id、expires_at、consumed_at | 短时授权码及一次性兑换状态 |
| sso_service_sessions | id、client_id、user_id、idp_session_id、session_hash、role_snapshot、issued_at、expires_at、revoked_at | 每个 SP 的独立本地会话 |
| sso_audit_events | id、client_id、user_id、event_type、reference、note、created_at | 登录、兑换、重放、登出和角色变更的审计记录 |

所有随机票据和 Session Token 只以 SHA-256 哈希形式存储。Flag 放在真实的身份事件、授权码兑换记录、SP 会话或登出审计记录中，不增加专用 Flag API。

## 7. 登出语义

必须把以下三种行为分开：

1. **SP Local Logout：** 仅结束当前应用的本地会话；其他 SP 和 IDP 会话保持有效。这是用户从某个应用退出的正常行为。
2. **IDP Global Logout：** 结束中心会话，并通过受支持的机制通知/撤销关联 SP 会话；其他 SP 不应继续保留有效访问。
3. **Account Disable / Role Change：** 管理员禁用账号或修改角色时，应使后续认证失败，并让现存 SP 会话按明确的撤销/刷新策略失效。

SSO 教学场景可以保留一个“旧版 SP”未正确接收全局登出通知，表现 SLO 不完整；但正常 SSO 路径必须有一条可验证的完整全局登出路径。

## 8. 实现顺序

### SSO 0.1：正常认证基础设施

1. 注册 SP 客户端与固定回调 URI。
2. 实现 Campus IDP 登录、中心会话和应用启动页。
3. 实现 state / nonce / PKCE S256 的授权请求。
4. 实现短时授权码、精确 client/redirect 绑定和单次兑换。
5. 实现 Academic、Finance、Housing、Support/Admin 的独立 SP Session。
6. 将现有业务路由按 SP 划分；保留当前账户注册、激活和既有漏洞场景。
7. 实现 SP 本地登出和 IDP 全局登出。

### SSO 0.2：教学漏洞切片

详细真实来源、上游补丁、业务改编和验收要求见 [SSO_VULNERABILITY_RESEARCH.md](SSO_VULNERABILITY_RESEARCH.md)。

建议首批按以下顺序加入：
1. Login CSRF / State 未绑定浏览器会话（FastAPI SSO CVE-2025-14546）；
2. 并发授权码重复兑换（Better Auth CVE-2026-53518）；
3. Cross-SP Authorization Code Misbinding（RFC 9700 / OWASP WSTG 教学重建，不冒称经典多 Authorization Server Mix-up）；
4. Incomplete Global Logout（SP 本地会话未随 IDP 全局登出撤销）。

第二批：Post-Logout Redirect URI Open Redirect、Session Fixation / Session ID Reuse、Stale Role Claims、Unsafe Account Linking 和 Step-up Authentication。

每个漏洞必须有独立的正常登录流程、攻击流程、负向授权测试、真实业务副作用、固定 Flag 和玩家侧 HTTP E2E。

## 9. SSO 验收标准

### 正常流程
- 第一次访问任一 SP 时需要登录 Campus IDP；
- 登录后访问另一个 SP 不再询问密码；
- 每个 SP 得到不同的本地会话 Cookie；
- SP 不能用其他 SP 的 Cookie；
- 未激活、禁用或不存在的用户不能完成 SSO；
- 角色/权限按 SP 的授权规则判断；
- SP Local Logout 只退出当前 SP；
- IDP Global Logout 结束所有已登记 SP 会话；
- 容器重启后已持久化的业务和审计记录保持一致，短期授权码按生命周期处理。

### 安全负向测试
- 错误/未知 client_id 被拒绝；
- 未登记或近似但不完全相同的 redirect_uri 被拒绝；
- 缺失、猜测、错配或重复 state 被拒绝；
- nonce 不匹配被拒绝；
- PKCE verifier 不匹配被拒绝；
- 过期、已兑换、跨 client 或跨 redirect_uri 的授权码被拒绝；
- 两个并发请求兑换同一个 code，最多一个成功；
- 被撤销的 IDP/SP Session 不能再访问受保护业务；
- 角色降级/账号禁用后，权限刷新和撤销策略生效；
- 不同用户、不同 SP 之间的会话不能互换。

## 10. 研究依据

- [RFC 9700 — OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html)：要求精确匹配已登记 redirect URI、阻止开放重定向、保护 CSRF、授权码与客户端/PKCE 绑定，并防止授权码重放。
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)：定义 Issuer、Subject、Audience、Expiration、Nonce 等身份断言验证要求；客户端必须验证 issuer 和 audience，按请求验证 nonce。
- [OpenID Connect RP-Initiated Logout 1.0](https://openid.net/specs/openid-connect-rpinitiated-1_0-final.html)：说明 RP 请求 IDP 登出后，IDP 还应通过支持的 Session Management、Front-Channel 或 Back-Channel Logout 机制通知相关 RP。
- [OWASP OAuth 2.0 Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html)：补充 OAuth 客户端、授权码和重定向安全实践。

这些规范用于提炼教学安全不变量。当前 SSO 0.1 的轻量流程不是对 OAuth 2.0 / OIDC 的完整实现或合规声明；跨技术栈阶段应优先使用成熟 OIDC Provider/Client 库。

---

**维护规则：** 新增 SSO Challenge 时同步更新覆盖矩阵、source-lock、Flag manifest、writeup、Challenge 文档、HTTP E2E 和重启持久化测试。只有真实 SP 登录流程和攻击路径均通过 CI 后，才可标记为“已实现”。
