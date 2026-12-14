# CampusHub — 旧实现代码审查与迁移建议

> 审查对象：PR #248（head `059373c9d287ee9257132dcd0051b950c24c6b48`）中的 CampusHub PHP 与 Campus Orientation Node.js。
> 审查方式：对照 PR 文件清单，读取 SSO 实现、业务路由、SQLite Schema、Seed、Node.js 安全模块、路由和现有设计文档。
> 本文是第一轮架构级审查，不等于逐行安全审计、浏览器互操作验收或漏洞 E2E 复测。
> 结论：**保留业务与教学资产，不能把旧 PR 整体合并为新架构。**

## 1. 总体结论

旧实现不是毫无价值。它已经包含不少真实校园业务和可复用教学场景：课程与分组、考试安排、成绩、校园卡充值/消费、维修工单、服务台查询、迎新身份激活、手机号变更、短信 OTP、部门审核和审计。

但它与本轮确定的目标架构有明显差异：

1. CampusHub 的所谓多个 SP（Academic、Finance、Housing、Support、Admin）仍是同一个 PHP 应用中的逻辑模块，不是独立应用或独立 Origin。
2. 旧 SSO 文档明确声明该实现不是 OAuth 2.0 / OpenID Connect 合规实现；没有看到 OIDC Discovery、JWKS、标准 Token Endpoint、UserInfo 等 Provider 接口。
3. PHP 业务用户模型以单一 `users.role` 和 `department` 字段为主，不能完整表达同一人员的多个身份、组织成员关系和范围角色。
4. Node.js Orientation 是独立 Express 应用，有自己的账号表、Session、OTP 和角色；尚未作为标准 OIDC RP 接入 Campus IDP。
5. 当前原型规划的图书馆、OA、独立办事大厅和更多校园服务，在旧代码中没有对应的完整独立业务应用。

因此：**不合并 PR #248，不整体复制旧架构；按业务模块拆分迁移。**

## 2. 已确认的旧实现结构

### 2.1 CampusHub PHP

旧实现包含：

- PHP 单体入口与服务端渲染页面；
- SQLite 单一数据库；
- 逻辑应用 ID：`idp`、`academic`、`finance`、`housing`、`support`、`admin`；
- 逻辑 SP 使用不同 Cookie 名称与服务端 Session 记录；
- 同一个 Docker 应用进程和同一 SQLite 数据库承载这些逻辑模块。

主要页面/业务处理包括：

- 登录、注册、账号激活、账号资料；
- 课程、课程详情、考试、成绩；
- 教师工作台；
- 校园卡、充值订单、支付模拟；
- 宿舍资产、维修工单；
- 信息化服务台查询；
- 管理后台与角色变更。

数据库已有表包括：

`users`, `courses`, `course_groups`, `enrollments`, `quizzes`, `quiz_overrides`, `grades`, `grade_recalc_logs`, `wallets`, `topup_orders`, `gateway_transactions`, `webhook_events`, `wallet_transactions`, `card_payment_intents`, `repair_assets`, `repair_tickets`, `identity_events`, `role_audit_logs`, `course_role_assignments`，以及旧 SSO 相关表。

### 2.2 旧 SSO 实现

**可以保留的工程思路：**

- IDP Session 与各逻辑 SP Session 使用不同 Cookie；
- Session ID 和授权码以 SHA-256 哈希形式存储；
- State、Nonce、PKCE S256；
- 授权码短时效；
- 通过条件 UPDATE 原子消费授权码；
- 兑换时校验 client、redirect URI、PKCE、Nonce 和 IDP Session；
- 区分 SP Local Logout 与 IDP Global Logout；
- 有 SSO 审计记录。

**不能误判为已完成的能力：**

旧 `SSO_DESIGN.md` 明确写明该实现是教学用简化授权码流程，不是 OAuth 2.0 或 OIDC 合规实现。所有逻辑 SP 仍在同一个 PHP 应用、SQLite 和 Docker 容器中。它没有证明跨 Origin、跨进程、跨语言的标准 OIDC 互操作。

本轮应把它定位为：**单应用内部的 SSO 概念验证和安全教学素材**，不是 Campus IDP 的最终实现。

后续真正的 Campus IDP 应使用成熟 OIDC Provider 库，提供实际 Discovery、JWKS、Authorization Endpoint、Token Endpoint，以及按需要实现 UserInfo、RP-Initiated Logout 等功能；PHP、Node.js、Python RP 分别用成熟 Client 库接入。

### 2.3 Campus Orientation Node.js

已确认：

- Node.js 22 系列；
- Express 5.1；
- SQLite（Node 内置 `node:sqlite`）；
- 自己的账号、学生资料、Session、OTP Challenge、短信测试收件箱、身份事件和审计日志；
- 自己的 Cookie 和 CSRF 机制；
- 新生登录、账号激活、手机号验证、密码找回、资料补充、抵校登记、绿色通道；
- 招生、辅导员、财务、现场核验和管理员等工作人员入口。

其 OTP 数据模型包含 account、Session、phone、purpose、code hash、attempts、expires、consumed 等字段；手机号变更的目标身份绑定缺陷是明确的教学场景，不能误改成“验证码太弱”。

**尚未实现的跨系统能力：** Orientation 当前是独立本地账号体系，不是 OIDC RP。正式接入时需要明确 Pre-admission Identity 到正式 Campus Identity 的认领/关联流程，不能直接复制 PHP Session 或共享数据库。

## 3. 旧业务与新架构的迁移决策

| 旧模块/场景 | 新架构归属 | 建议 | 原因 |
|---|---|---|---|
| PHP 登录、注册、激活 | Campus IDP | 重构/迁移身份生命周期业务 | 账号主数据应集中，但协议实现需标准化 |
| 旧 PHP SSO | Campus IDP / RP | 保留为研究与测试参考，不直接作为最终 IDP | 逻辑 SP，不是标准 OIDC |
| 课程、选课、课程分组 | 教务系统 | 保留业务概念，重做组织和教学班关系 | 当前 course 关系过于简化 |
| 考试安排与额外考试安排 | 教务系统 | 保留候选业务 | 需补充考试批次、课程班和审批状态 |
| 成绩与重新计算 | 教务系统 | 保留候选业务 | 需明确原始成绩、最终成绩、复核和发布状态 |
| 校园卡充值与钱包 | 校园卡/财务 | 保留交易场景，重新核对账务模型 | 余额快照与流水需要明确权威性 |
| 支付回调 | 校园卡/财务 | 保留教学场景，重新定义可信回调与幂等模型 | 真实交易边界值得教学 |
| 宿舍资产与维修工单 | 后勤/办事大厅 | 保留业务，扩展服务事项和部门流程 | 目前资产归属和工单范围较简单 |
| 服务台查询与角色披露 | 信息化服务台 | 保留候选场景，按真实服务台职责重构 | 不应把服务台做成全校任意数据查询入口 |
| 管理员角色修改 | IDP 管理/授权管理 | 不直接迁移单一全局 role 更新 | 应改为有范围、有效期和审计的角色分配 |
| Orientation 新生激活 | 迎新系统 | 高价值保留 | 已有独立 Node.js 业务和 E2E |
| Orientation 手机号绑定 | 迎新系统 | 高价值保留 | OTP 与目标账号绑定缺陷有明确业务语境 |
| Orientation 默认凭据 | 迎新系统 | 作为独立 Challenge 候选，重新核对业务合理性 | 需要保证初始凭据规则在公开材料中可发现 |
| Orientation 邮箱认证 | 迎新系统/身份中心 | 待逐行审查后决定 | 需区分邮箱验证、账号激活和账号恢复 |
| 图书馆 | Campus Library（Python） | 新建 | 旧实现无完整图书馆业务 |
| OA | Campus OA | 后续新增 | 不在第一期重复造通用工作流引擎 |
| 论坛 | Campus Forum（Node.js） | 后续新增 | 作为独立内容与 XSS 教学业务 |

## 4. 旧用户与授权模型的主要差距

旧 PHP Schema 的 `users` 表有单一 `role` 和 `department` 字段。它可以支撑当前有限演示账号，但无法直接满足：

- 一个教师同时是某个班主任或课程负责人；
- 一个教师只对自己承担的教学班有成绩管理权；
- 辅导员只管理负责学院/年级/班级；
- 财务、后勤和图书馆员按部门、校区或业务队列分配职责；
- 用户在不同业务系统中拥有不同且可撤销的范围角色；
- 同一身份因毕业、调岗或离职而发生生命周期变化。

旧 Schema 已有 `course_role_assignments`，这是值得保留的局部范围角色思路；但它不能替代完整的组织成员关系和范围授权模型。

迁移时不要把所有旧 `role` 值直接映射成全局 RBAC 超级权限。应先建立用户、组织、成员关系、角色分配，再逐个业务检查对象归属。

## 5. 旧业务代码的优先审查顺序

接下来逐个模块做深度审查，不整体重写：

1. **SSO 与身份：** 旧 PHP 逻辑、Session 轮换、全局登出、授权码消费、客户端绑定；决定哪些代码只留作教学参考。
2. **教务：** 选课、课程分组、考试调整、成绩重新计算、助教权限；检查课程/教学班和用户范围是否真实。
3. **校园卡：** 充值回调、支付状态、重复回调、钱包流水、并发消费；检查事务、幂等和账务一致性。
4. **后勤：** 维修资产归属、工单引用、受理/派单/完成状态、工作人员范围。
5. **服务台与管理：** 是否能查询超出职责范围的数据；角色变更是否有范围、审批和审计。
6. **迎新 Node.js：** 初始凭据、OTP、手机号绑定、密码恢复、工作人员角色和数据隔离；保留现有浏览器 E2E 的有效覆盖。

每个模块形成“保留 / 修改 / 重写 / 删除”清单，并把结论映射到新业务模型和第一批 Challenge。未审查的模块不得标记为可迁移。

## 6. 当前暂不做的改动

- 不合并 PR #248；
- 不把旧 PHP 的逻辑 SP 改名后宣称是 OIDC；
- 不把 Node.js Orientation 直接接入共享 PHP Session；
- 不在本轮重写全部业务代码；
- 不因为新架构有 Python 就立即把旧模块迁移到 Python；
- 不把旧的 Writeup、研究文档或课程目录改动自动带入新架构；
- 不创建 PR、不合并 main。

## 7. 本轮审查证据范围与限制

本轮直接检查了 PR #248 的文件清单、PHP SSO、PHP bootstrap、PHP actions、主要数据库 Schema 与 Seed、SSO 设计文档、Node.js Orientation 路由、安全模块、数据库 Schema、package.json 和现有浏览器/E2E 测试。

尚未完成：

- 对所有 PHP 页面和业务处理器逐行审查；
- 在容器中运行旧版本并复测全部 Challenge；
- 真实浏览器验证跨 Origin OIDC；
- 逐道验证 PR #248 的全部题面、Quiz、Flag 和公开 Writeup；
- 检查 Docker 镜像在新架构下的体积、启动与资源占用。

因此本文件只给出架构迁移判断，不替代后续代码级审计。
