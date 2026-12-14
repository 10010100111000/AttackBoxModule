# CampusHub — 应用部署与服务边界设计（第一期）

> 状态：部署设计建议，尚未实现。
> 原则：按业务和信任边界拆分，不按页面数量拆容器；保持 Docker Compose 级别的简单部署。

## 1. 第一阶段部署决策

第一期采用 **1 个独立身份中心 + 1 个 PHP 校园业务模块化单体 + 1 个 Node.js 迎新 RP**。

- Campus IDP：独立 Node.js 应用、独立数据库、独立 Origin；Provider 候选采用 `oidc-provider`（Node.js OpenID Certified Provider），由自有 Account Adapter 对接统一身份数据，不沿用旧 PHP 内部 SSO 作为标准实现。
- CampusHub PHP：先保留旧业务资产，重构成模块化单体，内部模块包括教务、校园卡、后勤/办事大厅、服务台；暂时一个镜像和一个数据库，模块间只能通过明确的服务层调用。
- Campus Orientation Node.js：独立应用、独立数据库、独立 Origin，接入 IDP 成为 OIDC RP；保留迎新业务和 OTP，不再独立维护长期登录密码。
- 统一门户：第一期由 PHP 页面承担轻量聚合，不额外部署大型 SPA。
- Python Library：第二阶段新增，作为独立 OIDC RP；本轮只冻结数据模型，不提前部署。
- OA、Forum：后续新增，第一期不部署。

## 2. 逻辑拓扑

```mermaid
flowchart TB
  Browser[用户浏览器]
  Proxy[反向代理 / TLS 入口]
  Browser --> Proxy

  subgraph Public[浏览器可访问的应用 Origin]
    IDP[Campus IDP\nOIDC Provider]
    HUB[CampusHub\nPHP 8.3 模块化单体]
    ORI[Campus Orientation\nNode.js 22 RP]
  end
  Proxy --> IDP
  Proxy --> HUB
  Proxy --> ORI

  subgraph Private[容器私有网络 / 数据层]
    IDB[(Identity DB)]
    HDB[(CampusHub DB)]
    ODB[(Orientation DB)]
  end
  IDP --> IDB
  HUB --> HDB
  ORI --> ODB
  HUB -. OIDC Redirect / Token .-> IDP
  ORI -. OIDC Redirect / Token .-> IDP
  HUB -. 受控 API / 用户上下文 .-> ORI
```

注：图中 HUB 与 ORI 之间的 API 连线只在确有迎新状态展示或受控建档需求时启用；默认业务数据仍由各自系统负责，不建立双向数据库共享。

## 3. Origin 与域名规划

开发环境可使用独立主机名：

| 应用 | 开发 Origin | 说明 |
|---|---|---|
| 学校门户 / CampusHub | `https://hub.campus.test` | 官网、门户和 PHP 业务 |
| Campus IDP | `https://id.campus.test` | OIDC Provider |
| 新生迎新 | `https://welcome.campus.test` | Node.js RP |
| 图书馆（第二阶段） | `https://library.campus.test` | Python RP |
| OA（后续） | `https://oa.campus.test` | 独立 RP |
| 论坛（后续） | `https://bbs.campus.test` | 独立 RP |

这些是本地实验域名示例，不代表生产域名。使用 hosts 或本地 DNS 指向反向代理。HTTPS 在开发环境也应尽量启用，以便验证 Secure Cookie 和跨 Origin 登录行为。

所有 Redirect URI 必须按完整 URI 注册；不使用通配符和任意回调。不同 RP 使用独立 client_id、密钥、回调地址和本地 Session Cookie。

## 4. 容器与进程边界

### 第一阶段建议容器

| 容器 | 运行时 | 数据卷 | 对浏览器暴露 | 说明 |
|---|---|---|---|---|
| `campus-proxy` | Nginx / Caddy 二选一 | 配置与证书 | 80/443 | 统一入口和 TLS 终止 |
| `campus-idp` | Node.js LTS + `oidc-provider` | `identity-data` | 仅经代理访问 | 独立认证边界；SQLite 持久化 Adapter，不用默认内存 Adapter |
| `campus-hub` | PHP 8.3 + SQLite/PDO | `hub-data` | 仅经代理访问 | 先保留模块化单体 |
| `campus-orientation` | Node.js 22 + SQLite | `orientation-data` | 仅经代理访问 | 独立迎新 RP |

暂不需要 Redis、Kafka、Kubernetes、Service Mesh 或独立数据库服务器。SQLite 适合当前单机教学靶场；如果未来要做真实并发/多副本场景，再单独评估 PostgreSQL。

## 4.1 Campus IDP 技术选型记录

**推荐候选：Node.js + `oidc-provider`，不是自写 OIDC Provider。**

理由：

- OpenID Foundation 的认证实现目录列出 `node oidc-provider`，并列有 OIDC Provider 及相关合规配置；项目官方文档也标注 OpenID Certified。
- 官方文档提供 Provider 的 Quick Start、Account 集成、Express/Koa 挂载、Adapter、Claims、Client、JWKS、PKCE、Cookie、Logout 等独立章节，适合只实现学校需要的功能，而不是部署完整 IAM 套件。
- 可将 IDP 认证账号查询接入 `campus_identity.accounts`，通过 Account Adapter 返回规范化 Subject 和最小 claims；Provider 自身授权码、Session、Grant 等状态由持久化 Adapter 管理。
- 现有迎新已经使用 Node.js 22，能复用运行环境与工程经验；但 IDP 仍是独立服务、独立 Origin、独立数据卷，不与迎新共享 Session 或数据库。

必须注意：

- 官方默认 Adapter 是内存实现，仅适合开发/测试；生产式教学部署必须实现持久化 Adapter。第一期可用 SQLite，需验证并发写、事务、清理过期记录和重启恢复。
- 不要开启不需要的 Dynamic Client Registration、Device Flow、CIBA、FAPI 等高级功能；第一期只配置 Authorization Code + PKCE S256、Discovery、JWKS、ID Token、UserInfo（按需）和 RP-Initiated Logout。
- 交互页面由 Campus IDP 自己实现，不能把默认开发交互页面直接暴露为成品登录体验。
- 版本必须固定，提交锁文件；升级前跑 OIDC conformance 和跨语言 RP 回归。

官方资料：
- oidc-provider 文档：https://oidc-provider.dev/
- Quick Start：https://oidc-provider.dev/getting-started/quick-start/
- Adapter 持久化要求：https://oidc-provider.dev/configuration/adapter/
- OpenID Foundation 认证实现目录：https://openid.net/certification/certified-openid-connect-implementations/

该选型已进入第一轮工程实现：

- 代码目录：`labs/campus-idp/`；
- Provider 版本固定为 `oidc-provider@9.16.1`；
- 已有中文 Login / Consent 交互、SQLite Adapter、静态 Client 注册、签名 JWKS 持久化和 Docker Compose 本地配置；
- 已强制 PKCE、禁用开发交互和动态客户端注册；
- CI 已覆盖 Adapter 原子消费/重放、异步 scrypt、HTTP Authorization Code + PKCE、UserInfo、授权码重放拒绝、JWKS 重启持久化和 Docker 镜像构建。

当前仍是工程初版，不代表完整 OIDC 互操作或生产验收通过。CI 未取得可核验的运行结果，package-lock 仍待生成并提交。

## 5. 网络信任边界

- 浏览器只访问反向代理的 80/443；应用容器端口不直接发布到宿主公网。
- IDP、PHP、Node 服务通过私有 Docker 网络通信。
- 数据卷分别挂载到各自容器，业务容器不挂载其他应用的数据库文件。
- 业务应用不读取 IDP 数据库，也不共享 IDP Cookie。
- RP 只通过 OIDC Discovery/JWKS/Token Endpoint 验证身份；用户登录后由 RP 自己建立本地 Session。
- 后端到后端 API 需独立认证并验证授权，不能因为处于 Docker 内网就信任任意调用方。
- 反向代理必须正确处理 Host、Forwarded、X-Forwarded-Proto；应用只信任明确的代理来源，不信任玩家可控的转发头。
- 不暴露 Node Inspector、PHP 开发诊断、SQLite 文件、备份、环境变量或调试日志。
- Healthcheck 只检查健康状态，不泄露版本、密钥、数据库路径或用户数据。

## 6. OIDC 登录时的请求路径

1. 浏览器访问 `hub.campus.test` 或 `welcome.campus.test`。
2. RP 检查自己的本地 Session；无会话则创建 state、nonce、PKCE verifier。
3. 浏览器跳转到 `id.campus.test` 的 Authorization Endpoint。
4. IDP 认证用户并签发一次性 Authorization Code。
5. 浏览器返回 RP 精确注册的 Callback。
6. RP 服务端向 IDP Token Endpoint 兑换 Code，验证签名、Issuer、Audience、Nonce、PKCE 和时效。
7. RP 以 `(iss, sub)` 映射本地用户，再执行本地业务授权。
8. RP 建立自己的 Host-only Session Cookie。

两个 RP 的 Session Cookie 不共享。IDP SSO Session 可让用户访问另一个 RP 时免于再次输入密码，但不意味着两个 RP 的本地业务 Session 或权限相同。

## 7. 数据同步和跨应用交互

第一期不建消息队列。只使用少量受控 HTTPS API：

- 迎新完成身份认领后，向身份中心发起受控 Account Link 请求；
- 身份中心只负责确认身份关联，不替迎新写入学籍；
- 迎新系统向教务/学籍系统提交“新生建档申请”，由教务系统验证后创建 Student Profile；
- 门户展示迎新状态、校园卡余额、借阅摘要时调用只读 API；
- 办事大厅聚合待办摘要时只取允许展示的摘要和跳转链接，实际审批仍回到所属业务应用；
- 所有跨系统请求记录调用方、用户上下文、资源 ID、目的和审计结果。

## 8. 资源与运行规模

面向当前单机教学靶场，初始建议：

- PHP CampusHub：1 个 Web 进程，按当前单容器方式运行；
- Node Orientation：1 个 Node 进程；
- IDP：1 个 Provider 进程；
- 每个应用 1 个 SQLite 数据文件和独立持久化卷；
- 反向代理 1 个实例；
- 所有容器设置 CPU/内存上限、非 root 用户、只读根文件系统（有写目录例外）、healthcheck 和日志轮转。

不要为追求“真实高校规模”在第一期模拟上万并发。教学重点是身份边界、业务授权、状态机和真实漏洞路径。

## 9. 漏洞场景与部署边界对应

| 教学主题 | 需要的部署条件 | 不能省略的真实边界 |
|---|---|---|
| OIDC Redirect / State / PKCE | IDP + 至少一个独立 Origin RP | 浏览器跳转、真实 Cookie 和 Callback |
| Token Issuer / Audience | 独立 RP Client 配置 | 不同 Client ID / Issuer 验证 |
| 跨 RP Session / Logout | 至少两个独立 RP | 独立进程、Origin 和 Session 存储 |
| 迎新 OTP / 身份绑定 | Node RP + IDP 账号映射 | OTP challenge 与目标身份绑定 |
| 教务 IDOR / 越权 | PHP 教务模块和真实课程数据 | 学生/教师/教学班关系 |
| 校园卡回调 | 独立网关模拟器或受控回调端点 | 签名、订单、金额、幂等 |
| 后勤资产归属 | 设备/房间/学生关联数据 | 资产所有权和维修范围 |
| 图书馆权限 | 第二阶段独立 Python RP | 独立 Origin 和读者/馆员授权 |

如果一个漏洞只需要单一 PHP 模块，就不要为了它增加一个容器；如果漏洞教学目标是跨 Origin SSO，就不能用同一 PHP 应用里的不同 URL 冒充真实 RP。

## 10. 开发和验收顺序

1. 基于 Node.js + `oidc-provider` 建立持久化 Adapter 与最小 Provider 配置，完成 Discovery/JWKS/Authorization/Token。
2. 建立 Hub 和 Orientation 两个独立 Origin，完成正常 OIDC Code + PKCE。
3. 用真实浏览器完成跨 Origin 登录、退出和 Cookie 检查。
4. 先迁移教务正常业务与角色范围授权。
5. 迁移迎新身份认领与 OTP。
6. 迁移校园卡与后勤的正常账务/工单闭环。
7. 建立负向授权测试和每个旧 Challenge 的独立 E2E。
8. 通过后才新增 Python 图书馆 RP。

## 11. 交付验收条件

- [ ] 浏览器可从 Hub 登录后进入 Orientation，不需要再次输入密码；
- [ ] Hub 和 Orientation 使用不同 Host-only Session Cookie；
- [ ] 修改一个 RP 的 Cookie 不会登录另一个 RP；
- [ ] IDP 登录成功不自动赋予 RP 的教师/财务/后勤权限；
- [ ] 错误 Issuer、Audience、Nonce、PKCE、Redirect URI 均被拒绝；
- [ ] 授权码不能重放或跨 Client 兑换；
- [ ] IDP Logout 的行为和各 RP 本地 Session 失效策略有测试；
- [ ] 业务容器无法直接读取其他应用数据库卷；
- [ ] 应用端口不直接暴露公网；
- [ ] 迎新账号认领后只关联身份，不复制密码；
- [ ] 所有用户和业务数据均为虚构教学数据。

## 12. 本轮明确不做

- 不直接合并旧 PR #248；
- 不将旧 PHP 内部逻辑 SP 宣称为标准 OIDC；
- 不把所有应用拆成微服务；
- 不部署完整 Keycloak/IAM 平台，除非后续证明轻量方案不够；
- 不提前部署 Python 图书馆、OA、论坛；
- 不引入真实支付、短信、学校账号或个人身份数据；
- 不创建 PR、不合并 main。

## 13. 第一只 PHP RP 的实现状态

已新增 `labs/campus-hub/php-rp/`，作为独立 PHP 8.3 OIDC Relying Party 样例：

- 使用 `hvatum/oauth2-openid-connect-client@0.6.0`；
- 从 Issuer Discovery 获取 Authorization、Token、UserInfo、JWKS 和 End Session 端点；
- 由客户端库处理 PKCE、Nonce、ID Token 签名/Issuer/Audience 验证；
- RP 自己验证 State，并在 Token 兑换时传入授权响应的 `iss`；
- PHP 使用独立 Host-only Session Cookie，登录成功后轮换 Session ID；
- 仅在服务端 Session 中短期保存 ID Token，以便发起 RP-Initiated Logout；
- 当前只展示认证身份，不包含教务业务，也不从 IDP 读取角色权限。

本地联调使用 `labs/campus-hub/compose.yaml` 同时启动 IDP 和 PHP RP。Docker 网络将 `id.campus.test` 解析到 IDP 容器；宿主浏览器通过 hosts 文件将相同名称解析到本机端口映射。这样浏览器看到的 Issuer 与容器内 Token 请求使用相同 URL，不需要改写 Issuer 或回调地址。

此 PHP RP 目前仍需 CI Composer 依赖解析、真实浏览器联调和负向授权测试；不得将静态页面或单元测试等同于跨 Origin SSO 已完整验收。

### 13.1 PHP RP 实现进展

已建立 `labs/campus-hub/php-rp/`：

- PHP 8.3 + `hvatum/oauth2-openid-connect-client@0.6.0`；
- 服务端 Authorization Code + PKCE；
- State / Nonce / Issuer 校验；
- 独立 PHP Session，登录成功轮换 Session ID；
- UserInfo Subject 与 ID Token Subject 一致性由客户端库验证；
- 本地登出与 RP-Initiated Logout；
- 独立 Docker 镜像和 `labs/campus-hub/compose.yaml` 联合部署。

当前 PHP RP 只验证身份并展示最小身份资料，不包含教务业务，也不代表完整跨 Origin 浏览器验收。Composer 依赖锁、PHP CI 和真实浏览器联调必须通过后才能标记为已验收。
