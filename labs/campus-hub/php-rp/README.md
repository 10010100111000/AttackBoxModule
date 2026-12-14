# CampusHub PHP RP — 统一身份认证接入样例

这是 Campus IDP 的第一个独立 PHP Relying Party。它只验证 OIDC 身份并建立自己的 PHP Session，不读取 IDP 数据库，不共享 IDP Cookie。

## 技术选型

- PHP 8.3；
- `hvatum/oauth2-openid-connect-client` 0.6.0；
- Authorization Code + PKCE S256；
- OIDC Discovery、JWKS、ID Token、UserInfo；
- RFC 9207 Authorization Response Issuer 参数校验；
- PHP Host-only Session Cookie。

该客户端库从 Issuer Discovery 自动发现 Authorization、Token、UserInfo 和 JWKS 端点，并负责 ID Token 验证、Nonce 和 PKCE 处理。业务代码仍显式验证 State，并在 Token 交换时传入 `iss`。

## 本地运行

1. 复制 `.env.example` 为 `.env`。
2. 将 `OIDC_CLIENT_SECRET` 设置为与 Campus IDP 的 `CAMPUSHUB_CLIENT_SECRET` 完全相同的随机值。
3. 确保 IDP 静态客户端回调地址为：
   `http://hub.campus.test:8080/oidc/callback`
4. 安装 Composer 依赖：

```sh
composer install
```

5. 启动 PHP 服务：

```sh
php -S 127.0.0.1:8080 -t public public/router.php
```

6. 访问 `http://hub.campus.test:8080/`，点击统一身份认证登录。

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
