# TTP Academy — 新生迎新与网上预报到

**状态：** 0.1.0 基础实现已通过 CI；Node.js + Express + SQLite 独立应用。Flag、正式 Challenge 和跨技术栈 OIDC 尚未交付。  
**业务定位：** 中国高校风格的新生网上预报到、账号激活、资料确认、抵校登记和工作人员办理。  
**技术栈：** Node.js 22.16.0、Express 5.1.0、Node 内置 SQLite、服务端渲染 HTML。  
**身份边界：** 新生预报到阶段使用独立的录取身份；Campus IDP 的跨 Origin OIDC 接入属于后续阶段。  
**数据：** 所有姓名、考生号、学号、手机号和业务记录均为 TTP 虚构测试数据。

## 1. 玩家入口

- 首页：/
- 报到指南：/guide
- 新生登录：/login
- 个人迎新工作台：/portal
- 工作人员工作台：/staff
- 实验短信收件箱：/lab/sms-inbox

容器端口：8080。只应接入隔离的 Lab 网络。

**CI：** [HTTP / OTP / Desktop Chromium / restart acceptance #47632296626](https://github.com/10010100111000/AttackBoxModule/actions/runs/47632296626)。桌面浏览器视口 1440×1000；镜像 230,756,626 bytes；运行样本 16.79 MiB / 384 MiB、11 PIDs。该结果是 CI 验收，不代替后续人工页面与安全复核。

## 2. 测试账号

新生初始密码采用 TTP 虚构规则：录取账号（考生号或学号）后六位。该规则仅用于训练数据，不代表所有高校的真实策略。

| 身份 | 账号 | 初始密码 | 测试手机号 |
|---|---|---|---|
| 本科新生 | 20261234567890 | 567890 | 13800000099 |
| 本科新生 | 20261234567891 | 567891 | 13800000001 |
| 研究生 | 2026003001 | 003001 | 13800000002 |
| 招生办 | admission_zhou | AdmissionDemo2026! | — |
| 学院辅导员 | counselor_chen | CounselorDemo2026! | — |
| 财务处 | finance_li | FinanceDemo2026! | — |
| 现场报到 | checkin_wang | CheckinDemo2026! | — |
| 系统管理员 | orientation_admin | OrientationAdmin2026! | — |

## 3. SMS 传输

默认 SMS_TRANSPORT=lab-inbox，通过隔离的本地投递收件箱为保留测试号码提供确定性短信投递，方便在没有真实 SIM 卡的 CI/CTF 环境中验证正常流程。收件箱不是目标应用的身份服务，也不代表真实运营商。

如需真实短信，可配置 SMS_TRANSPORT=twilio、TWILIO_ACCOUNT_SID、TWILIO_AUTH_TOKEN 和 TWILIO_FROM。不得把凭据提交到仓库。短信验证码不通过激活 HTTP 响应返回。

## 4. 本地构建

~~~sh
docker build -t ttp-campus-orientation:0.1.0 labs/campus-orientation
docker run -d --name campus-orientation -p 127.0.0.1:8080:8080 -v campus-orientation-data:/var/lib/campus-orientation ttp-campus-orientation:0.1.0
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

## 6. 来源与实现边界

- 高校迎新流程来自 ORIENTATION_SYSTEM_RESEARCH.md 中记录的官方指南研究。
- 页面、业务流程和 Node.js 应用由 TTP 自行实现，不声称复刻某所高校的私有系统。
- SMS Alert CVE-2026-15014 仅作为手机号验证状态绑定缺陷的来源依据；本应用是报告驱动的教学重建，不是 SMS Alert 插件本身。
- 不包含真实招生名单、身份证号码、真实手机号或真实学生信息。
