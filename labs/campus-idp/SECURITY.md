# Campus IDP 安全约束

以下约束是实现和验收条件，不是可选的部署建议。

## 认证与身份

- 只允许 active 账号完成交互登录；pending_activation、suspended、disabled 均拒绝。
- 密码只保存 scrypt 派生摘要，不记录密码、OTP 或恢复码。
- 登录错误对账号存在与否保持相同响应。
- 登录失败按账号与来源组合限速；审计记录不得包含密码或 Token。
- OIDC Subject 使用随机 Account UUID，不使用学号、工号、邮箱或用户名。
- findAccount 必须再次检查账号状态，避免账号在登录后被停用仍继续签发新的身份声明。

## OIDC

- 只注册明确的第一方 Web Client；不启用动态客户端注册。
- 仅允许 Authorization Code；PKCE 使用 Provider 默认的强制策略，不允许 plain。
- 每个 RP 使用独立 Client Secret、精确 Redirect URI、独立 Cookie 和独立 Session。
- Provider 私钥 JWKS 必须持久化并限制文件权限；不得提交仓库。
- Cookie 签名密钥必须随机生成并支持轮换。
- 生产 Issuer 必须是 HTTPS 外部地址，代理转发头只接受可信反向代理。
- ID Token 不承载课程、成绩、财务、学籍或完整组织/角色数据。

## 持久化 Adapter

- ReplayDetection.upsert 必须是原子 insert-if-absent；未过期条目不能被覆盖。
- consume 必须原子地只允许第一次消费；重复消费必须拒绝。
- Session、Interaction、Grant 和 Token 数据必须写入持久化存储。
- Adapter 过期判断使用 Unix 秒，并在读取时拒绝过期记录。
- Grant 撤销必须删除所有带相同 grantId 的关联模型记录。

## 浏览器交互

- 登录与授权页面必须有短时、单次使用、与 Interaction UID 绑定的 CSRF Token。
- POST 请求必须校验 Origin 与 Issuer Origin 完全一致。
- 登录、授权响应设置 Cache-Control: no-store。
- 动态文本必须 HTML 转义；CSP 禁止内联脚本、对象和 iframe。
- 不在错误响应中暴露账号是否存在。

## 当前已知未完成项

- 尚未完成 OIDC Conformance Suite；
- 尚未完成 PHP 与 Node.js RP 的真实浏览器跨 Origin 验收；
- 尚未完成 Back-Channel Logout；
- 尚未完成 MFA、密码找回、账号激活管理；
- Node 22 的内置 SQLite 当前仍需 --experimental-sqlite，升级 Node 时必须重新验证；
- npm install 后必须提交 package-lock.json，镜像构建改用 npm ci。
