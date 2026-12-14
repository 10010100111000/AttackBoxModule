# CampusHub — Campus IDP 与 OIDC / SSO 流程设计

> 状态：协议设计基线；尚未实现或通过互操作验收。
> 目标：建立一个教学用途、遵循标准协议的统一身份认证中心，并让 PHP、Node.js、Python 应用作为独立 RP 接入。

## 1. 组件与信任边界

- **Campus IDP：** 唯一身份提供方，负责认证用户并签发 OIDC Token。
- **Relying Party（RP）：** CampusHub PHP、Campus Orientation Node.js、Campus Library Python 等独立应用。
- **Browser：** 用户代理，承载顶层跳转和各 RP 自己的 Cookie。
- **RP local session store：** 每个应用独立维护，不共享 IDP Session Cookie 或数据库 Session 表。
- **Key material：** IDP 使用非对称密钥签署 ID Token；RP 通过 JWKS 获取公钥。

建议本地实验域名采用不同 Host，例如：

- `idp.campus.test`
- `hub.campus.test`
- `orientation.campus.test`
- `library.campus.test`
- `forum.campus.test`

统一入口由隔离实验网络内的反向代理路由。实际外部域名、端口和协议确定后，再生成对应 Client 注册和 Redirect URI。不要把开发机 localhost 回调、生产域名或容器内部地址混用。

## 2. 标准流程选择

浏览器登录采用 OpenID Connect Authorization Code Flow + PKCE（S256）。

不使用 Implicit Flow，不把 Access Token 放在 URL Fragment，不把密码直接交给 RP，不用自定义共享 Cookie 模拟 SSO。

每个 RP 注册独立 Client：

- 唯一 `client_id`；
- 精确的 `redirect_uri` 白名单；
- 明确的 Token Endpoint 认证方式；
- 是否允许 Refresh Token；
- 允许的 Scope；
- 登出回调 URI（若实现 RP-Initiated Logout）。

第一阶段优先使用 Public Client + PKCE，或在服务端 RP 中使用 Confidential Client + PKCE。具体 Client 类型按部署形态确定；不要为了省事让所有应用共用同一 Client Secret。

## 3. 登录交互

1. 用户访问 RP 受保护页面。
2. RP 检查自己的本地 Session；没有有效会话则生成高熵 `state`、`nonce` 和 PKCE `code_verifier`，计算 S256 `code_challenge`。
3. RP 将短时效登录事务保存在服务端 Session/事务存储中，并将浏览器重定向到 IDP Authorization Endpoint。
4. IDP 校验 `client_id`、精确 `redirect_uri`、`response_type=code`、允许的 Scope、PKCE 参数和请求格式。
5. IDP 如无有效 IDP Session，则呈现登录页并认证用户；已有有效 IDP Session 时可在不再次输入密码的情况下继续授权。
6. IDP 创建短时效、单次使用、绑定 Client、Redirect URI、Subject、PKCE challenge 和 IDP Session 的 Authorization Code。
7. 浏览器携带 Code 与原 State 返回 RP 的固定 Callback。
8. RP 校验 State 与本地登录事务一致；不匹配即拒绝。
9. RP 服务端向 Token Endpoint 交换 Code，并提交原始 Code Verifier。授权码只能成功兑换一次。
10. RP 验证 ID Token 签名、允许的算法、Issuer、Audience、必要时的 `azp`、`exp`、`iat`、Nonce；还应按配置处理 `auth_time`、`acr` 等声明。
11. RP 使用 `(iss, sub)` 映射本地账户，检查账户状态和本地业务授权。
12. RP 轮换/新建自己的 Session ID，建立本地登录态；不把 ID Token 当作长期 Session Cookie。

## 4. 关键协议端点

最小 OIDC Provider 端点：

- `/.well-known/openid-configuration`：Discovery Metadata；
- `/authorize`：Authorization Endpoint；
- `/token`：Token Endpoint；
- `/jwks.json`：公开签名公钥；
- `/userinfo`：按 Access Token 返回允许披露的用户资料；
- `/logout`：IDP 本地会话退出；
- 可选 `/revocation`：Token 撤销；
- 可选 RP-Initiated Logout 配套端点。

每个端点都要按 OIDC/OAuth 规范定义请求方法、参数、错误响应、缓存策略和认证要求。Discovery 文档必须与实际支持的功能一致，不能宣告尚未实现的能力。

## 5. 必须验证的协议约束

### 5.1 Authorization Endpoint

- 仅接受已注册且启用的 Client；
- Redirect URI 必须与预注册值精确匹配；
- 禁止通配符、任意子域或开放重定向；
- 仅允许支持的 Response Type / Scope；
- 对浏览器授权请求要求 State；
- OIDC 请求要求 Nonce；
- 强制 PKCE S256；
- 授权码短时效、随机、高熵、一次性；
- 授权码记录绑定 Client、Subject、Redirect URI、PKCE Challenge 和 IDP Session。

### 5.2 Token Endpoint

- 仅允许 POST；
- 校验 Client 认证方式；
- 验证 Code 未过期、未消费、Client 与 Redirect URI 匹配；
- 验证 PKCE Code Verifier；
- 以事务或原子条件更新确保 Code 只兑换一次；
- 不在日志、错误页或 URL 中泄露 Token；
- 对重复兑换返回标准错误。

### 5.3 ID Token

RP 至少校验：

- 签名有效，算法在允许列表中；
- `iss` 与预配置 Issuer 完全一致；
- `aud` 包含当前 Client ID；
- 多 Audience 时按规范检查 `azp`；
- `exp` 未过期，`iat` 合理；
- `nonce` 与原始认证请求匹配；
- 使用可信 JWKS，正确处理 `kid` 轮换；
- 不接受 `alg=none` 或不受信任的动态密钥 URL。

UserInfo 返回的 `sub` 必须与 ID Token 的 `sub` 一致。

## 6. Session 与登出

### 6.1 Cookie

- IDP 使用自己的 Host-only Session Cookie；
- 每个 RP 使用自己的 Host-only Session Cookie；
- Cookie 设置 HttpOnly、Secure（HTTPS 部署）和合适的 SameSite；
- 登录成功后轮换 Session ID；
- Session 仅保存必要身份映射与 CSRF 状态，不保存密码或原始 Token 作为永久凭据。

不要通过设置宽泛的父域 Cookie 来共享登录态。SSO 是协议跳转和 Token 验证，不是 Cookie 共享。

### 6.2 登出语义

必须分别说明：

- RP Local Logout：只清除当前 RP 本地 Session；
- IDP Logout：清除 IDP Session；
- RP-Initiated Logout：RP 请求 IDP 结束认证会话；
- Back-Channel / Front-Channel Logout：仅在确实实现并验证后才宣称支持；
- Token Revocation：撤销 Token 与撤销 RP 本地 Session 是不同动作。

第一期先实现清晰的 RP 本地登出和 IDP 登出流程，再评估跨 RP 登出通知。不能把跳转到 IDP 的退出页面等同于所有 RP 的 Session 已经即时销毁。

## 7. MFA / OTP 设计边界

MFA 可作为后续认证能力，不要把短信验证码作为唯一认证机制或把测试短信收件箱暴露成生产功能。

OTP Challenge 至少绑定：

- Account / Subject；
- 具体验证用途（注册激活、登录二次验证、手机号变更、密码恢复等）；
- 目标手机号或因素；
- 当前认证事务 / Session；
- 过期时间；
- 失败次数；
- 单次消费状态。

最终业务处理器必须再次检查已验证身份与目标操作对象一致。不能仅凭 Session 中的 `verified=true` 授权任意账号变更。

## 8. 教学漏洞分期

先实现并通过正常协议测试，再以单独配置的易受攻击版本或明确的 Challenge 场景植入缺陷。生产式基线和故意漏洞路径必须清楚区分。

| 阶段 | 候选教学缺陷 | 玩家可观察的安全边界 |
|---|---|---|
| SSO-1 | Redirect URI 校验缺陷 | Authorization Code 被送往非预期回调 |
| SSO-2 | State 校验缺失/错误 | 登录事务与浏览器请求未绑定 |
| SSO-3 | PKCE 校验错误 | Code 未正确绑定原始客户端事务 |
| SSO-4 | Nonce / ID Token 校验错误 | 认证响应未绑定原始请求 |
| SSO-5 | Issuer / Audience 混淆 | Token 被错误 RP 接受 |
| SSO-6 | Code 重放或跨 Client 兑换 | 授权码单次性/客户端绑定失效 |
| SSO-7 | Account Linking 缺陷 | 外部 Subject 错误关联本地用户 |
| SSO-8 | RP 角色映射/授权缺陷 | 登录身份被误当成业务权限 |
| SSO-9 | Logout / Session 不一致 | 已退出或禁用身份仍有可用应用会话 |

不必把每个条目都实现。每个场景都要能说明：正确行为是什么、缺陷在哪里、攻击者需要什么条件、影响是什么、修复如何验证。

## 9. 互操作验收

至少建立以下测试矩阵：

| Provider / RP | PHP RP | Node.js RP | Python RP |
|---|---:|---:|---:|
| Campus IDP | 必测 | 必测 | 必测 |

验收包括：

1. 三种 RP 均通过标准 OIDC Discovery 获取元数据；
2. 三种 RP 均完成 Code + PKCE 登录；
3. State、Nonce、Issuer、Audience、签名、过期时间负面测试；
4. 错误 Redirect URI 被 IDP 拒绝；
5. Authorization Code 不能重复兑换或跨 Client 兑换；
6. 各 RP 的 Session Cookie 不共享；
7. 同一用户访问不同 RP 可实现 SSO，但各 RP 的业务授权独立；
8. 用户禁用、IDP Session 撤销和 RP Session 失效策略有明确测试；
9. 使用真实浏览器验证顶层跳转、Cookie、回调和登出行为，而不只调用内部函数；
10. 至少使用一个独立 OIDC 测试客户端或成熟协议测试工具对 Provider 做一致性检查。

## 10. 参考标准

实现时以正式规范为准，避免凭记忆实现协议：

- OpenID Connect Core 1.0：`https://openid.net/specs/openid-connect-core-1_0.html`
- OpenID Connect Discovery 1.0：`https://openid.net/specs/openid-connect-discovery-1_0.html`
- OAuth 2.0 Security Best Current Practice (RFC 9700)：`https://www.rfc-editor.org/rfc/rfc9700.html`
- PKCE (RFC 7636)：`https://www.rfc-editor.org/rfc/rfc7636.html`
- JWT (RFC 7519)：`https://www.rfc-editor.org/rfc/rfc7519.html`
- JWT Best Current Practices (RFC 8725)：`https://www.rfc-editor.org/rfc/rfc8725.html`

## 11. 第一阶段明确不做

- 不自行设计 JWT 签名算法；
- 不使用 Implicit Flow；
- 不把 Access Token 放在浏览器 URL；
- 不让所有 RP 共用 Client Secret；
- 不宣称支持未实现的 Back-Channel Logout、Refresh Token Rotation 或动态客户端注册；
- 不把 ID Token 当作 API Access Token；
- 不把 SSO 登录成功当成业务授权成功；
- 不以自写协议代码的单元测试代替真实 RP 互操作测试。
