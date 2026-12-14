# Campus IDP — TTP大学统一身份认证中心

独立 Node.js OpenID Connect Provider。使用 `oidc-provider` 处理 OAuth 2.0 / OIDC 协议；本项目只实现学校账号、中文交互页面、客户端注册配置和持久化存储，不自行实现授权码、Token 或签名协议。

## 当前实现范围

- OIDC Provider 基础工程；
- Discovery、JWKS、Authorization、Token、UserInfo（由 Provider 提供）；
- Authorization Code Flow；
- 对所有已注册 Web Client 强制 PKCE；
- 静态注册两个服务端 RP：PHP CampusHub、Node.js Orientation；
- SQLite 持久化 Adapter，覆盖 Provider 模型、过期、单次消费和 Grant 撤销；
- 中文登录与授权确认交互；
- 账号状态检查、scrypt 密码验证、登录失败限速；
- 独立持久化签名密钥与 Cookie 签名密钥配置；
- 认证审计事件。

尚未完成：真实跨 Origin 浏览器互操作、正式 TLS/反向代理部署验收、MFA、密码找回、账号激活管理界面、OIDC Conformance Suite。

## 本地开发

准备 Node.js 22.24.0。当前使用 Node 内置 `node:sqlite`，Node 22 需要启用 `--experimental-sqlite`。

1. 配置本地 DNS/hosts，将以下名称指向 `127.0.0.1`：
   - `id.campus.test`
   - `hub.campus.test`
   - `welcome.campus.test`
2. 复制环境模板并替换本地密钥：

```sh
cp .env.example .env
```

3. 安装依赖并生成锁文件：

```sh
npm install
```

仓库已提交 `package-lock.json`。常规安装使用 `npm ci`；只有主动修改依赖版本时才运行 `npm install` 并重新审查锁文件。

4. 启动本地容器：

```sh
docker compose up --build -d
```

5. 创建两个仅供本地使用的测试账号：

```sh
docker compose exec campus-idp npm run seed:dev
```

6. 检查 Provider Discovery：

```sh
curl http://id.campus.test:8081/.well-known/openid-configuration
```

本地 IDP 地址为 `http://id.campus.test:8081`。Compose 只将端口绑定到本机回环地址。实际部署应由反向代理提供 HTTPS，并确保 `ISSUER` 与浏览器可见的外部地址完全一致。若代理终止 TLS，设置 `TRUST_PROXY=true`，并且只允许来自可信代理的转发头。

## 测试账号

Seed 命令会创建：

- `student.demo`：虚构学生；
- `teacher.demo`：虚构教师。

两者使用运行 Seed 命令时设置的 `CAMPUS_SEED_PASSWORD`。Seed 不覆盖已有账号，不会在未显式设置密码时创建默认密码。

## 客户端

- `campushub-php`：Confidential Web Client，Authorization Code + PKCE，Client Secret Basic；
- `campus-orientation-node`：独立 Confidential Web Client，Authorization Code + PKCE，Client Secret Basic。

Client ID、回调 URI 和退出回调 URI固定在服务端配置，不开放动态客户端注册。每个 RP 使用独立 Secret 和独立 Session Cookie。

## 持久化与密钥

- SQLite 数据库：`identity.sqlite`；
- Provider 授权码、Session、Grant、Token 和 Interaction：`oidc_artifacts`；
- OIDC 私钥 JWKS：`oidc-signing-jwks.json`，首次启动生成并以 0600 权限保存；
- Cookie 签名密钥通过 `COOKIE_SIGNING_KEYS` 配置；生产环境要求至少两把密钥，按新密钥在前的顺序轮换；
- 数据目录必须使用独立持久化卷并限制访问。

不要把数据目录、JWKS 私钥、Cookie 密钥或 Client Secret 提交到 Git。

## 安全边界

- IDP 只认证用户并提供标准身份声明；各 RP 自己执行业务授权。
- OIDC Subject 是随机 Account UUID，不是学号、工号、邮箱或用户名。
- 禁用、冻结或未激活的账号不能完成登录。
- 不启用 Dynamic Client Registration、Device Flow、Client Credentials、Implicit Flow。
- 不在 Token 中放入课程、成绩、财务、完整组织或业务角色数据。
- 生产环境必须使用 HTTPS、可信反向代理和随机密钥。
- 当前 Node SQLite 运行时仍带 experimental 标记；升级 Node LTS 时必须重新运行完整测试。

## 验收状态

本目录当前是第一轮可运行实现，不宣称已通过完整 OIDC 互操作或生产安全验收。必须完成 Adapter 原子消费测试、授权码重放负向测试、浏览器 SSO、错误 Issuer/Audience/Nonce/PKCE/Redirect URI 测试后，才能进入下一阶段。

## CI 验收覆盖

Campus IDP CI 当前覆盖：

- SQLite Adapter 的持久化、原子消费、重放拒绝和 Grant 撤销；
- 异步 scrypt 密码哈希与错误密码验证；
- 启动真实 HTTP Provider，完成 Authorization Code + PKCE 登录与授权确认；
- Token Endpoint 兑换、ID Token 核心声明、UserInfo Subject 一致性；
- 授权码重复兑换拒绝；
- IDP 重启后签名 JWKS 的 `kid` 保持不变；
- Docker 镜像构建。

这属于服务端 HTTP 集成测试，不等于真实浏览器的跨 Origin Cookie 验收，也不等于 PHP / Node.js / Python RP 已全部互操作。
