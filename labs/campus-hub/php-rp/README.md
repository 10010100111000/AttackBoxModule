# CampusHub PHP RP — 统一身份认证接入样例

这是 Campus IDP 的第一个独立 PHP Relying Party。它只验证 OIDC 身份并建立自己的 PHP Session，不读取 IDP 数据库，不共享 IDP Cookie。当前只作为跨 Origin 登录样例，不代表教务业务已经迁移，也不授予课程、成绩或管理权限。

## 技术选型

- PHP 8.3；
- `hvatum/oauth2-openid-connect-client` 0.6.0；
- Authorization Code + PKCE S256；
- OIDC Discovery、JWKS、ID Token、UserInfo；
- RFC 9207 Authorization Response Issuer 参数校验；
- PHP Host-only Session Cookie。

该客户端库从 Issuer Discovery 自动发现 Authorization、Token、UserInfo 和 JWKS 端点，并负责 ID Token 验证、Nonce 和 PKCE 处理。业务代码仍显式验证 State，并在 Token 交换时传入 `iss`。

## 本地运行（推荐使用整套 Lab Compose）

1. 在 `labs/campus-idp/` 复制 `.env.example` 为 `.env`；在本目录复制 `.env.example` 为 `.env`。
2. 生成一个随机 Client Secret，并将同一个值分别填入 IDP 的 `CAMPUSHUB_CLIENT_SECRET` 与本 RP 的 `OIDC_CLIENT_SECRET`。迎新系统使用另一份独立 Client Secret。
3. 确保本机 hosts/DNS 将 `id.campus.test` 和 `hub.campus.test` 指向 `127.0.0.1`。
4. 从 `labs/campus-hub/` 目录启动 IDP 与 PHP RP：

```sh
docker compose up --build -d
docker compose exec campus-idp npm run seed:dev
```

5. 访问 `http://hub.campus.test:8080/`，点击统一身份认证登录。浏览器会跳转到 `http://id.campus.test:8081/`；容器内部则通过 Docker 网络别名访问同一个 Issuer。

也可以在本目录执行 `composer install`，然后用 PHP 内置服务器独立运行 RP；这种方式要求宿主机能解析 `id.campus.test`。

## 当前流程

- `/login`：生成 State、Nonce、PKCE Verifier，并跳转到 Campus IDP；
- `/oidc/callback`：验证 State，使用 Code + Verifier 兑换 Token，验证 Issuer、签名、Audience、Nonce 和 UserInfo Subject；
- `/`：展示已认证的最小身份信息；
- `/logout`：POST + CSRF，清除本地 Session，并在支持时使用 ID Token Hint 发起 IDP RP-Initiated Logout；
- `/health`：健康检查。

## 安全边界

- RP 的 Client Secret 仅存在服务端环境变量中；
- 不将 Access Token 展示给浏览器或写入前端；
- 仅在服务端 Session 中短期保存 ID Token，以便发起 RP-Initiated Logout；
- 登录成功后轮换 PHP Session ID；
- Session Cookie 为 Host-only、HttpOnly、SameSite=Lax；生产环境强制 Secure；
- State、Nonce、PKCE Verifier 存储在服务端 Session，回调后立即清理；
- 本地 Session 退出与 IDP 全局登出是不同动作；
- 认证成功不自动获得教师、财务、辅导员等业务权限。

## 当前未完成

- 尚未与 Node.js Orientation 做真实跨 Origin 浏览器联调；
- 尚未完成 PHP Session 固定、CSRF、Cookie、登出和错误回调的专项 E2E；
- 当前仅展示认证身份，不代表教务业务功能已迁移；
- 需要通过独立浏览器测试验证 IDP 与 PHP RP 的 Cookie 和重定向行为。
