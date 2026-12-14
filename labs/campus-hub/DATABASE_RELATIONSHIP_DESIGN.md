# CampusHub — 数据库关系设计（第一期）

> 状态：拟冻结设计，尚未建表或迁移。
> 依据：当前组织身份模型、全校业务域规划，以及旧 PR #248 的 PHP SQLite / Node.js SQLite Schema 审查。
> 目标：关系清楚、便于实现和 E2E；不建设通用 IAM/ERP/BPM 平台。

## 1. 设计决策摘要

1. **一个学校身份目录，多个业务数据库。** Campus IDP 是账号、认证凭据、OIDC Subject 和认证会话的权威来源；业务应用不共享 IDP 数据库。
2. **统一身份不等于共享业务主键。** 每个 RP 使用 `(issuer, subject)` 映射本地账户；业务系统不直接信任浏览器提交的 user_id、student_no 或 role。
3. **Person 与 Account 分开。** Person 表示学校中的自然人；Account 表示可登录主体。新生预录取身份可先有独立 Applicant 记录，完成受控认领后关联到正式 Person / Account。
4. **组织归属与角色分开。** Membership 表达“属于哪个组织”；Role Assignment 表达“在什么范围承担什么职责”；Permission 是角色可执行的操作。
5. **业务数据留在权威应用。** 成绩由教务系统写入，迎新资料由迎新系统维护，借阅由图书馆维护，钱包和流水由校园卡系统维护，申请与审批由办事大厅/业务模块维护。
6. **第一期不拆成微服务迷宫。** Campus IDP、现有 PHP CampusHub 模块、Node.js 迎新先形成清晰部署边界；Python 图书馆等新 RP 在需要时再加入。

## 2. 数据库边界总览

| 数据库 | 权威数据 | 禁止承担的职责 |
|---|---|---|
| `campus_identity` | Person、Account、Credential、External Identity、MFA、组织目录、Membership、Role Assignment、OIDC Client、IDP Session | 课程成绩、校园卡余额、借阅记录 |
| `campus_academic` | 学期、课程、教学班、授课分配、选课、考试、成绩、复核 | 登录密码、IDP Session |
| `campus_orientation` | 录取批次、录取记录、新生资料、预报到状态、OTP 业务挑战、迎新审核 | 长期学校密码、学校主身份目录 |
| `campus_services`（第一期可作为 PHP 模块） | 服务目录、申请、流程实例、审批任务、办理记录、后勤工单 | 其他业务应用的任意数据写入 |
| `campus_card`（可暂留现有 PHP 数据库模块） | 校园卡、账户流水、充值订单、支付事件、退款 | IDP 凭据、课程成绩 |
| `campus_library`（后续 Python RP） | 书目、馆藏副本、读者档案、借阅、续借、预约 | 学校账号密码 |
| `campus_oa`（后续） | 公文、传阅、会议、用印、资产申请 | 统一身份认证主数据 |

**现实迁移约束：** 旧 PHP 项目当前把 Academic、Finance、Housing、Support 等逻辑模块放在一个 SQLite 数据库中。第一期可以先维持一个物理数据库、按模块划分表和 Repository；但新代码必须按上述权威边界组织，不允许跨模块随意更新别的模块表。真正拆库应在业务和 E2E 稳定后进行。

## 3. 身份与组织 ER 模型

### 3.1 核心表

#### `persons`

- `id`：内部 UUID 主键；
- `legal_name`、`display_name`；
- `person_status`：active / deceased / merged 等受控状态（第一期只需 active / inactive）；
- `created_at`、`updated_at`。

只存学校确实需要的个人基础资料。身份证号等高敏感标识不作为登录名，不在教学原型中存真实数据。

#### `accounts`

- `id`：UUID；
- `person_id`：可空外键，预录取阶段尚未正式认领时可为空；
- `username`：唯一登录标识；
- `account_status`：pending_activation / active / suspended / disabled；
- `created_at`、`updated_at`。

一个 Person 可以有多个 Account 的特殊场景（测试身份、外部协作身份）应显式授权；普通学生/教师默认一个主 Account。

#### `credentials`

- `id`、`account_id`；
- `credential_type`：password / passkey / recovery_code；
- `secret_hash`、`created_at`、`expires_at`、`revoked_at`。

不保存明文密码、OTP 或恢复码。密码算法和参数由 IDP 统一维护。

#### `external_identities`

- `id`、`account_id`、`issuer`、`subject`、`created_at`；
- 唯一约束：`(issuer, subject)`；
- 不用 email、姓名、手机号或学号作为 OIDC 身份关联的唯一条件。

#### `organizations`

- `id`、`parent_id`、`org_type`、`org_code`、`name`、`status`；
- 组织类型至少包括 university / faculty / department / major / class / functional_department / campus / service_team；
- 学院和职能部门属于不同组织类型，不应强制组成同一种学院层级。

#### `memberships`

- `id`、`person_id`、`organization_id`；
- `membership_type`：student / employee / teacher / applicant / contractor；
- `valid_from`、`valid_until`、`status`；
- 可记录主归属标记，但不能把“主学院”当作全部授权范围。

#### `role_assignments`

- `id`、`account_id`、`role_code`；
- `scope_type`、`scope_id`；
- `valid_from`、`valid_until`、`assigned_by`、`revoked_at`；
- 例：teacher + course_section:SEC-2026-FALL-01；counselor + class:CYBER-2601；finance_staff + department:FINANCE；
- 角色分配应可审计、可撤销、有范围和有效期。

#### `role_permissions`

- `role_code`、`permission_code`；
- 例：`grade.read`、`grade.submit`、`grade.recalculate`、`repair.ticket.assign`；
- 第一阶段使用静态受控权限映射，不开发动态权限 DSL。

### 3.2 学生和员工档案

#### `student_profiles`

`person_id`、`student_no`、`admission_type`、`cohort_id`、`major_id`、`class_id`、`enrollment_status`、`enrolled_at`、`graduated_at`。

学号是业务编号，不是跨系统认证主键。学生转专业、转班时更新组织关系并保留历史。

#### `staff_profiles`

`person_id`、`employee_no`、`employment_status`、`joined_at`、`left_at`。

教师、辅导员、财务人员和后勤人员的岗位范围通过 Membership + Role Assignment 表达，不增加一个全局万能 staff_role 字段。

### 3.3 ER 图

```mermaid
erDiagram
  PERSONS ||--o{ ACCOUNTS : owns
  ACCOUNTS ||--o{ CREDENTIALS : authenticates
  ACCOUNTS ||--o{ EXTERNAL_IDENTITIES : maps
  PERSONS ||--o{ MEMBERSHIPS : belongs
  ORGANIZATIONS ||--o{ MEMBERSHIPS : contains
  ORGANIZATIONS ||--o{ ORGANIZATIONS : parent
  ACCOUNTS ||--o{ ROLE_ASSIGNMENTS : receives
  ROLE_PERMISSIONS ||--o{ ROLE_ASSIGNMENTS : grants
  PERSONS ||--o| STUDENT_PROFILES : student
  PERSONS ||--o| STAFF_PROFILES : employee
```

## 4. 教务数据库关系

### 4.1 核心实体

- `terms`：学年学期，定义选课、授课和成绩所属时间范围；
- `courses`：课程主数据，含课程编号、名称、学分、课程性质和开课学院；
- `course_sections`：课程在某学期实际开设的教学班；
- `teaching_assignments`：教师与教学班的授课关系，含 instructor / assistant 等教学职责；
- `section_groups`：教学班内分组，必须属于唯一 Section；
- `enrollments`：学生与 Section 的选课关系，含 enrolled / waitlisted / dropped 等状态；
- `class_sessions`：课表时间、教室和授课周次；
- `exams`：教学班考试安排；
- `exam_accommodations`：学生在某次考试中的特殊安排，关联同一 Section 的 Exam 与 Student；
- `grades`：学生在教学班中的成绩记录；
- `grade_review_requests`：学生发起的成绩复核申请；
- `grade_change_events`：成绩修改、复核、重算和发布的不可变审计事件。

### 4.2 关键关系与约束

- Course 1:N Course Section；
- Term 1:N Course Section；
- Course Section M:N Teacher，通过 Teaching Assignment；
- Course Section M:N Student，通过 Enrollment；
- Course Section 1:N Group；
- Course Section 1:N Exam；
- Exam 1:N Exam Accommodation；
- Enrollment 1:0..1 Grade（第一期每个选课记录最多一条最终成绩；补考/多次成绩可后续扩展）；
- Grade 1:N Grade Review Request（允许多次复核请求，但必须有状态和原因）；
- Grade 1:N Grade Change Event。

使用复合唯一约束避免跨课程引用：

- `section_groups(section_id, id)` 可作为复合外键目标；
- `enrollments(student_id, section_id)` 唯一；
- `teaching_assignments(teacher_id, section_id, assignment_type)` 唯一；
- `exam_accommodations(exam_id, student_id)` 唯一；
- 对 Exam / Accommodation 使用复合外键，确保 Accommodation 所属 Section 与 Exam 所属 Section 一致；
- Grade 的 student_id + section_id 必须对应有效 Enrollment。

### 4.3 教务 ER 图

```mermaid
erDiagram
  TERMS ||--o{ COURSE_SECTIONS : schedules
  COURSES ||--o{ COURSE_SECTIONS : opens
  COURSE_SECTIONS ||--o{ TEACHING_ASSIGNMENTS : staffed
  COURSE_SECTIONS ||--o{ SECTION_GROUPS : contains
  COURSE_SECTIONS ||--o{ ENROLLMENTS : accepts
  COURSE_SECTIONS ||--o{ EXAMS : assesses
  COURSE_SECTIONS ||--o{ CLASS_SESSIONS : timetables
  PERSONS ||--o{ TEACHING_ASSIGNMENTS : teaches
  PERSONS ||--o{ ENROLLMENTS : studies
  ENROLLMENTS ||--o| GRADES : receives
  EXAMS ||--o{ EXAM_ACCOMMODATIONS : adjusts
  PERSONS ||--o{ EXAM_ACCOMMODATIONS : receives
  GRADES ||--o{ GRADE_REVIEW_REQUESTS : challenged
  GRADES ||--o{ GRADE_CHANGE_EVENTS : audited
```

### 4.4 成绩状态链

成绩不是一个可由任意已登录用户直接改写的数字。第一期建议：

1. draft：教师录入草稿；
2. submitted：教师提交；
3. under_review：教务/授权岗位复核；
4. approved：审核通过；
5. published：学生可见；
6. corrected：通过有审计的更正流程更新。

学生只能创建 `grade_review_request`，不能调用重算功能。重算是教师/教务后台的受限操作；重算规则、输入成绩、输出成绩、操作者、原因和时间必须有记录。

## 5. 迎新数据库关系

迎新系统保留独立的业务数据库，不维护长期学校密码。

- `admission_batches`：招生批次；
- `admission_records`：录取记录，包含 candidate_no、admission_type、拟录取学院/专业和报到状态；
- `applicant_profiles`：新生补充资料；
- `identity_claims`：预录取身份认领流程，关联 admission_record、IDP account、验证因素和审计；
- `onboarding_tasks`：资料确认、缴费状态核验、行程登记、绿色通道、现场报到等任务；
- `otp_challenges`：短期业务验证挑战，绑定 account、session、phone、purpose、target resource；
- `onboarding_reviews`：学院审核、财务审核、现场核验记录；
- `arrival_records`：抵校/现场报到事件；
- `audit_events`：迎新业务审计。

录取记录认领后只保存 IDP Account 的不透明标识或受控映射，不把密码复制到 Orientation 数据库。Applicant Profile 不能凭客户端传入的 candidate_no 直接改写成其他人的身份。

## 6. 办事大厅与后勤数据库

第一期先做一个具体流程，不实现通用低代码流程设计器。

- `service_catalog`：服务事项、归属部门、开放状态、申请资格、办理时限；
- `service_form_versions`：版本化表单定义；
- `service_applications`：申请人、事项、表单版本、当前状态；
- `application_attachments`：附件元数据和对象归属；
- `workflow_instances`：某个申请的流程实例；
- `workflow_tasks`：当前/历史审批任务、指派对象、部门和状态；
- `workflow_events`：提交、受理、退回、转办、通过、拒绝、办结等不可变事件；
- `repair_assets`：宿舍/楼栋/房间/设备关系和责任归属；
- `repair_tickets`：报修申请与资产关联；
- `repair_assignments`：维修班组/人员派单；
- `repair_work_logs`：维修处理记录；
- `applicant_confirmations`：申请人验收与评价。

第一期流程状态：draft → submitted → accepted / returned → assigned → processing → waiting_confirmation → completed；拒绝/撤回作为独立终态或受控分支。每次迁移都要校验当前状态、操作者角色、部门范围和目标状态，不能接受客户端任意 status。

## 7. 校园卡账务关系

- `campus_cards`：卡片状态与持有人；
- `wallet_accounts`：账户状态与当前余额快照；
- `ledger_transactions`：不可变借贷流水，含唯一业务参考号；
- `topup_orders`：充值订单；
- `payment_attempts`：支付尝试及外部交易引用；
- `gateway_events`：回调原文摘要、签名验证结果、幂等键和处理状态；
- `refund_orders`：关联原始充值/消费交易的退款单；
- `reconciliation_runs`：账务对账记录。

约束：

- 余额快照必须可由账本重建或核对；
- 充值回调从服务端权威订单读取用户和金额，不能相信客户端回调载荷指定入账对象；
- 回调签名、Issuer/商户、订单号、金额、币种和订单状态必须匹配；
- `gateway_events.idempotency_key` 唯一；
- 订单状态、钱包余额、账本流水在一个事务内一致更新；
- 扣款使用带余额条件的原子更新或事务锁，禁止只依赖旧 snapshot；
- 退款总额不能超过原交易可退金额。

## 8. 图书馆与 OA 后续数据库

### 图书馆

`bibliographic_records`（书目）1:N `item_copies`（馆藏副本）；Person 1:1 `reader_profiles`；Reader 1:N `loans`；Loan 关联 Item Copy；Reader 1:N `reservations`；馆员通过范围角色绑定 Branch / Library Unit。

### OA

`departments`、`staff_positions`、`documents`、`document_recipients`、`circulation_tasks`、`meeting_rooms`、`meeting_bookings`、`seal_requests`、`asset_requests`、`approval_events`。公文可读权限和审批权限分开；会议室预订用资源+时间区间约束避免重叠。

## 9. 旧数据迁移映射

| 旧表/字段 | 新目标 | 迁移注意事项 |
|---|---|---|
| PHP `users` | IDP Account + Person + Profile + Membership | 不能把单一 `role` 直接迁移成全局权限 |
| PHP `users.department` | Organization + Membership | 需区分学院与职能部门 |
| PHP `courses` | Courses + Course Sections | 旧 Course 混合课程和开课实例，迁移时拆开 |
| PHP `course_groups` | Section Groups | Group 必须绑定具体 Section |
| PHP `enrollments` | Enrollments | 旧记录可能引用其他课程 Group，导入前验证并隔离异常 |
| PHP `quizzes` | Exams | 关联 Course Section，不只关联 Course |
| PHP `quiz_overrides` | Exam Accommodations | 校验 Exam / Student / Section 组合 |
| PHP `grades` | Grades + Grade Change Events | 旧重算记录不等于完整成绩审批历史 |
| PHP `wallets` | Wallet Accounts | 对照旧交易流水重建余额 |
| PHP `topup_orders` / `gateway_transactions` | Topup Orders / Payment Attempts | 保留原始引用和状态，不信任用户载荷 |
| PHP `wallet_transactions` | Ledger Transactions | 检查是否存在没有流水的余额变化 |
| PHP `repair_assets` / `repair_tickets` | Assets / Repair Tickets / Assignments | 迁移前校验资产 owner 与房间关系 |
| Node `accounts` | IDP Account 映射 | 不复制密码哈希到 IDP；受控认领 |
| Node `students` | Admission Record + Applicant Profile | 预录取和正式学籍分开 |
| Node `otp_challenges` | Orientation Business Challenges | 保留用途、Session、目标资源绑定 |

迁移不在第一期直接自动执行。先导入虚构 Seed 数据，验证关系和业务路径，再设计一次性迁移脚本。

## 10. 第一版不建的东西

- 不建通用多租户 IAM；
- 不建复杂 ABAC DSL；
- 不建完整 ERP 财务总账；
- 不建通用低代码 BPM；
- 不建分布式事件总线；
- 不建跨应用共享数据库外键；
- 不为所有业务建独立微服务；
- 不复制真实高校个人信息；
- 不在 OIDC Token 中塞入完整组织树、成绩、财务或学籍数据。

## 11. 建表前验收清单

- [ ] 同一 Person 可以拥有 Student + Teacher 两种 Membership；
- [ ] 教师在 Section A 有授课分配，不自动拥有 Section B；
- [ ] 辅导员的 Role Assignment 只覆盖指定学院/年级/班级；
- [ ] Course Group 必须属于选课对应的 Section；
- [ ] Exam Accommodation 的 Exam、Student、Section 关系一致；
- [ ] 学生成绩复核不能直接触发成绩重算；
- [ ] 迎新 Applicant 不能通过替换 candidate_no 认领他人录取记录；
- [ ] OTP 绑定账号、Session、用途、手机号和目标资源；
- [ ] 校园卡重复回调不会重复入账；
- [ ] 两笔并发消费不能把余额扣成负数；
- [ ] 学生不能把其他人的设备关联到自己的维修申请；
- [ ] 维修人员只能处理负责范围或已分派工单；
- [ ] RP 数据库不包含 IDP 密码或可重用 Session Cookie；
- [ ] 业务系统间没有未经授权的直接数据库访问。
