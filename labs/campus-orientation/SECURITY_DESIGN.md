# Campus Orientation — 身份架构与安全场景

**状态：** 0.3.0 两道 Challenge 的独立玩家路径 E2E 已通过 CI #47703046855；第二题完整跨账号手机号变更、密码找回和目标私有 Flag 已实测。源码与 CI 截图复核已完成；独立人工平台验收与后续跨技术栈 OIDC 仍待完成。  
**关联项目：** CampusHub / Campus IDP / Digital Campus。  
**设计目标：** 先把新生预报到身份生命周期做成真实可用的业务，再将正式学生身份接入跨技术栈 SSO。

## 1. SSO 决策：先本地预报到，激活后接入 Campus IDP

迎新应用应成为数字校园的独立 SP，但不能让尚未激活正式学生身份的新生完全依赖 Campus IDP。

采用两阶段身份：

1. **Pre-admission Identity：** 新生使用考生号或学号进入迎新应用，完成手机验证、录取信息确认和账号激活。
2. **Campus Identity：** 激活完成后，迎新账号与正式 Campus IDP 身份建立显式关联。后续访问教务、财务、图书馆等系统使用统一身份认证。

当前 lab/campus-hub-sso 中的 Campus SSO 0.1 是 PHP 单应用中的教学授权码流程和逻辑 SP；它没有提供独立 Origin 的标准 OIDC Provider。因此 Node.js 应用不能复制 app/sso.php、共享 PHP Session 或读取 CampusHub 数据库。

跨技术栈接入前，先把 Campus IDP 升级为标准 OpenID Connect Provider，再由 Node.js 应用使用成熟 OIDC Client。账号关联使用经验证的 iss + sub，不能仅凭手机号、邮箱或客户端提交的学号自动合并账号。关联流程必须重新验证两侧身份，并绑定 state、nonce 和回调请求。

第一版保留独立的迎新 Session；不实现伪 OIDC、内部共享 Cookie 或自制跨语言票据。

## 2. 预报到认证流程

- 本科生使用考生号；研究生使用学号。
- TTP 虚构初始密码规则为录取账号后六位，用于独立的默认凭据教学场景。
- 首次登录进入受限激活状态，不直接获得正式学生工作台权限。
- 激活流程要求短信验证码验证、录取身份确认和设置新密码。
- OTP 由 CSPRNG 生成，5 分钟有效、单次消费、最多 5 次错误尝试；哈希比较使用 timingSafeEqual；同一手机号和用途 30 秒冷却，手机号变更另有同一账号和用途 30 秒冷却。
- 默认训练传输为隔离的本地 SMS inbox；真实短信可配置 Twilio。/lab/sms-inbox 不要求登录，但只读取当前浏览器 Session 发起的测试短信，因此匿名密码找回流程也能取回自己的测试 OTP；其他 Session 无法读取。单元测试验证同一 Session 可读取该 Session 发起的不同账号 OTP，其他 Session 无法读取。测试投递工具不应被描述为运营商短信服务。
- Session Cookie 使用 HttpOnly、SameSite=Lax；登录时轮换 Session，密码重置时撤销目标账号既有 Session。HTTPS 反向代理部署应设置 `COOKIE_SECURE=1` 启用 Secure 属性；隔离 HTTP CI 默认关闭。CSRF Token 对所有状态变更请求校验。
- 所有身份数据均为虚构数据。

## 3. 首批安全学习点

### 3.1 可预测初始凭据 / Predictable Default Credentials

来源依据：多所高校公开迎新指南确实使用证件号片段或其他确定性规则作为初始密码，但各校策略不同。TTP 使用自己的虚构规则，不宣称任何具体高校采用同一规则。

学习目标：
- 从公开迎新说明识别账号格式与初始密码规则；
- 区分可预测默认凭据、单账号 Password Brute Force 和多账号 Password Spraying；
- 理解首次登录后强制改密、账号状态和受限会话。

**TTP 0.2.0 已实现：** [新生初始凭据](../../challenges/campus-orientation-default-credentials/新生初始凭据.md)。公开指南说明账号后六位规则，公开新生名单提供虚构账号；一个历史迁移账号被错误标记为 active，却没有轮换初始密码。玩家登录后从该学生自己的通知记录中取得 Flag。此场景是可预测默认凭据，不是经典 Password Spraying，因为每个账号的后六位密码不同。

该 Challenge 使用独立的版本化 Flag Manifest 和玩家侧 HTTP 验收。Flag 位于关联到目标学生 account_id 的 student_messages 业务记录中，不由登录接口直接返回。

### 3.2 手机验证状态未绑定目标身份（0.3.0 已实现）

真实来源：SMS Alert – SMS & OTP for WooCommerce WordPress 插件 [CVE-2026-15014 / GHSA-6h5p-ffrw-w4fc](https://github.com/advisories/GHSA-6h5p-ffrw-w4fc)，CWE-288（Authentication Bypass Using an Alternate Path or Channel）。受影响版本为 3.9.7 及以前，修复版本为 3.9.8。原漏洞是未绑定手机号的 `$_SESSION['sa_mobile_verified']` 布尔状态被用于注册流程，后续请求可以提交另一手机号解析目标账户；原漏洞无需先登录。

TTP 改编：
- 学生在个人工作台申请手机号变更，服务端向用户提交的新手机号发送 OTP；
- OTP 本身仍绑定当前账号、手机号、用途和 Session；
- 最终手机号变更处理器从客户端提交的 student_no 查找待修改记录；
- 处理器检查 OTP 状态和手机号，但故意遗漏 verified_account_id 与目标学生 account_id 的比较；
- 手机号、身份事件、审计记录和 Session 验证状态清理在同一数据库事务中提交；因此可以把当前学生的验证结果用于修改另一名学生的恢复手机号，再通过正常密码找回流程影响目标账号。

**已实现路径：** [手机验证身份绑定](../../challenges/campus-orientation-phone-binding/手机验证身份绑定.md)。这道题刻意保留 OTP 的随机性、过期、单次消费和限流；漏洞在于验证结果被用于错误的目标身份，而不是验证码被破解。CI #47703046855 通过了完整玩家路径：第一题历史账号立足点 → A 验证手机号 → 将手机号变更请求指向 B → 在 A 的 Session 中接收 B 的密码找回 OTP → 重置 B 密码 → 以 B 登录并读取 B 的私有 Flag。该 CI 还验证匿名密码找回、跨 Session 短信隔离、重置后撤销 B 的既有 Session、工作人员角色/学院数据边界、桌面及扩展 390px 移动页面和重启持久化。

**漏洞边界：** 这是受 CVE-2026-15014 启发的 TTP 自行设计改编，不是原插件源码复现，也不声称复现其 unauthenticated、phone-unbound boolean 根因。TTP 版本需要先完成第一道题取得学生 Session；OTP 仍绑定发起账号、手机号、用途和 Session，故意缺陷改为最终手机号变更处理器没有比较 `verified_account_id` 与 `target.account_id`。OTP 本身仍保持随机、短时、单次、尝试次数限制和发送冷却；哈希比较使用 timingSafeEqual。手机号、身份事件、审计记录和 Session 验证状态清理在同一事务中提交。CI #47703046855 已通过两道 Challenge 完整玩家路径、匿名密码找回、短信 Session 隔离、手机号变更账号级发送冷却、密码重置后既有 Session 撤销、工作人员角色/学院边界、桌面与扩展 390px 移动页面和重启持久化。

### 3.3 后续候选

- OTP 跨用途复用：手机号绑定验证码被密码重置流程接受。
- OTP 重放：成功验证后没有原子消费或失效。
- OTP 速率限制绕过：验证码尝试计数与账号/会话/手机号的绑定错误。
- 手机号变更未重新验证旧因子：已登录会话可以静默替换恢复渠道。
- 密码找回状态混淆：重置令牌与目标账号、用途、浏览器会话不匹配。
- 短信发送滥用：发送频率、国家/地区限制和费用上限不足。

这些场景应分开核对根因，不能为了增加 Flag 把同一 OTP 缺陷拆成多道题。

## 4. 与 Campus SSO 漏洞规划的边界

迎新应用优先考察录取身份、手机号绑定、账号激活、恢复流程和默认凭据。

以下漏洞留在 Campus IDP / SSO 专项，不在迎新应用重复实现：
- Login CSRF / State 未绑定浏览器；
- 授权码并发重复兑换；
- 跨 SP 授权码受众混淆；
- 不完整全局登出；
- Post-Logout Open Redirect；
- SSO Session Fixation / 旧角色声明。

这样 CampusHub SSO 题目覆盖协议与跨应用信任边界，Campus Orientation 覆盖新生身份生命周期和短信验证业务逻辑。

## 5. 修复设计

安全版本必须：
- OTP Challenge 绑定 account_id、规范化手机号、用途、发起 Session 和过期时间；
- 最终激活时重新核对当前录取身份与 OTP Challenge 的绑定；
- 成功验证和消费使用原子条件更新，禁止并发重复消费；
- 重新发送验证码时使旧 Challenge 失效；
- 错误尝试按账号、手机号和来源实施限制；
- 手机号变更要求旧因子或更高保证级别的重新认证，并发送变更通知；
- 不在 HTTP 响应、普通日志或公开静态文件中泄露 OTP；
- 激活前的 Session 只能访问激活流程，不能访问正式学生业务；
- 全部身份数据使用虚构样本。
