# TTP Academy — 新生迎新与网上预报到

**状态：** 0.3.0 两道认证 Challenge 的完整玩家路径均已通过独立 HTTP E2E。第二题已验证跨账号手机号变更、正常密码找回、目标账号私有 Flag、匿名找回与短信 Session 隔离、密码重置后的既有 Session 撤销。工作人员权限和桌面/390px 移动页面验收通过。跨技术栈 OIDC 属于后续阶段；源码与 CI 截图复核已完成，独立人工平台验收仍待完成。  
**业务定位：** 中国高校风格的新生网上预报到、账号激活、资料确认、抵校登记和工作人员办理。  
**技术栈：** Node.js 22.16.0、Express 5.1.0、Node 内置 SQLite、服务端渲染 HTML。  
**身份边界：** 新生预报到阶段使用独立的录取身份；Campus IDP 的跨 Origin OIDC 接入属于后续阶段。  
**分支基线：** 2026-12-07 已将 main 的 `5da759608d547d48a413888ea99f5a3c42cd98e8` 同步到 `lab/campus-hub-sso`；合并提交为 `3ca95bcadb154efc67949c7d1b0576e29da03302`。课程目录保留了 Pollution、CampusHub 与 Campus Orientation 三项记录。该同步不代表已创建 PR 或合并到 main。  
**数据：** 所有姓名、考生号、学号、手机号和业务记录均为 TTP 虚构测试数据。

## 1. 玩家入口

- 首页：/
- 报到指南：/guide
- 新生登录：/login
- 个人迎新工作台：/portal
- 工作人员工作台：/staff
- 新生名单公示：/admission-roster
- 个人通知：/portal/messages
- 手机号变更：/portal/phone-change
- 密码找回：/forgot-password（统一响应，成功后撤销该账号的既有 Session 与待处理 OTP）
- 实验短信收件箱（无需登录；仅查看当前浏览器 Session 发起的测试短信）：/lab/sms-inbox

容器端口：8080。只应接入隔离的 Lab 网络。

**0.3.0 CI：** [Run #47699535546](https://github.com/10010100111000/AttackBoxModule/actions/runs/47699535546) 全部通过：4 项 OTP / 短信单元测试、Flag 映射、第一题默认凭据与私有通知 Flag、第二题完整跨账号手机号变更 → 密码找回 → 目标私有通知 Flag 玩家链、匿名密码找回、短信 Session 隔离、密码重置后的既有 Session 撤销、学生/财务/辅导员/现场报到角色边界、辅导员学院名单隔离、财务与现场报到名单访问拒绝、桌面 Chromium、学生及四类工作人员 390px 移动页面、重启持久化。实验短信收件箱无需登录，但仅按 session_hash 读取当前浏览器会话发起的测试短信。镜像 230,783,703 bytes；运行样本 16.82 MiB / 384 MiB、11 PIDs。

## 2. 测试账号

新生初始密码采用 TTP 虚构规则：录取账号（考生号或学号）后六位。该规则仅用于训练数据，不代表所有高校的真实策略。

| 身份 | 账号 | 初始密码 | 测试手机号 |
|---|---|---|---|
| 本科新生 | 20261234567890 | 567890 | 13800000099 |
| 本科新生 | 20261234567891 | 567891 | 13800000001 |
| 研究生 | 2026003001 | 003001 | 13800000002 |
| 历史导入本科生（Challenge 1 / 操作账号） | 20261234567892 | 567892 | 13800000003 |
| 新生账号恢复测试对象（Challenge 2） | 20261234567893 | 不公开（随机初始密钥） | 13800000004 |
| 招生办 | admission_zhou | AdmissionDemo2026! | — |
| 学院辅导员 | counselor_chen | CounselorDemo2026! | — |
| 财务处 | finance_li | FinanceDemo2026! | — |
| 现场报到 | checkin_wang | CheckinDemo2026! | — |
| 系统管理员 | orientation_admin | OrientationAdmin2026! | — |

## 3. SMS 传输

默认 SMS_TRANSPORT=lab-inbox，通过隔离的本地投递收件箱为虚构测试号码提供确定性短信投递。验证码发送对同一手机号+用途设置 30 秒冷却；手机号变更还对同一账号+用途设置 30 秒冷却，避免单个账号连续向不同号码发起发送。/lab/sms-inbox 不要求登录，但只显示当前浏览器 Session 发起的测试短信；匿名密码找回和已登录业务均可使用，其他浏览器 Session 无法查询该会话的验证码。它不是目标应用的身份服务，也不代表真实运营商。

如需真实短信，可配置 SMS_TRANSPORT=twilio、TWILIO_ACCOUNT_SID、TWILIO_AUTH_TOKEN 和 TWILIO_FROM。不得把凭据提交到仓库。短信验证码不通过激活 HTTP 响应返回。通过 HTTPS 反向代理部署时设置 COOKIE_SECURE=1，让 Session Cookie 带 Secure 属性；本地隔离 HTTP CI 默认不启用。

## 4. 本地构建

~~~sh
docker build -t ttp-campus-orientation:0.3.0 labs/campus-orientation
docker run -d --name campus-orientation -p 127.0.0.1:8080:8080 -v campus-orientation-data:/var/lib/campus-orientation ttp-campus-orientation:0.3.0
~~~

访问 http://127.0.0.1:8080/。请不要将包含教学漏洞的靶机端口暴露到公网。

## 5. 普通业务

- 公开迎新首页、报到指南、常见问题；
- 新生考生号/学号登录、短信验证和账号激活；
- 个人资料确认、抵校行程登记、宿舍查询；
- 缴费状态和绿色通道申请；
- 招生办名单、辅导员资料审核、财务审核、现场核验；
- 工作人员操作审计；
- SQLite 数据持久化；
- 桌面 Chromium 普通导航与学生/财务页面验收。

## 6. 首批 Challenge

| Challenge | 业务入口 | 核心考点 | 状态 |
|---|---|---|---|
| [新生初始凭据](../../challenges/campus-orientation-default-credentials/新生初始凭据.md) | 迎新指南 / 新生名单 / 个人通知 | 可预测默认凭据、账号生命周期迁移 | 0.2.0 CI 通过 |
| [手机验证身份绑定](../../challenges/campus-orientation-phone-binding/手机验证身份绑定.md) | 手机号变更 / 密码找回 / 个人通知 | OTP 验证状态与目标账号绑定、账号恢复链 | 完整跨账号玩家链 E2E 通过（#47699535546） |

注意：账号后六位是每个账号独立的可预测默认密码，不应称为经典 Password Spraying。短信收件箱无需登录，但仅展示当前浏览器 Session 发起的测试短信，不向其他 Session 共享。

## 7. 来源与实现边界

- 高校迎新流程来自 ORIENTATION_SYSTEM_RESEARCH.md 中记录的官方指南研究。
- 页面、业务流程和 Node.js 应用由 TTP 自行实现，不声称复刻某所高校的私有系统。
- SMS Alert CVE-2026-15014 作为手机号验证状态绑定问题的研究来源；本题是 TTP 自行设计的目标账号绑定改编，不是 SMS Alert 插件本身，也不声称复现其原始代码。
- 不包含真实招生名单、身份证号码、真实手机号或真实学生信息。
- 默认凭据 Challenge 是 TTP 自行设计的合成账号迁移缺陷，不声称复现第三方 CVE。
