# CampusHub — 学校组织与身份模型

> 状态：设计基线；尚未实现。
> 适用范围：Campus IDP 及所有校园业务应用。

## 1. 建模目标

模型需要表达一所中型虚构大学的常见组织与人员关系，同时保持实现简单。身份、组织归属、业务角色、业务对象权限必须分开，不将所有权限塞进一个全局 role 字段。

核心区分：

- **Person / Account：** 自然人或系统账户主体。一个人原则上有一个学校主账户。
- **Identity：** 用户用于认证的凭据或外部身份标识，例如本地密码、OIDC Subject、MFA 因素。
- **Membership：** 用户与学校、学院、专业、班级或部门之间的组织关系。
- **Role：** 用户在某个范围内承担的职责，例如全校系统管理员、学院辅导员、课程教师。
- **Permission：** 对某类资源执行某种操作的能力。
- **Resource ownership / scope：** 课程、成绩、订单、工单等业务对象实际归属。

身份认证成功不能自动授予任意业务权限。

## 2. 学校组织结构

建议第一期支持以下结构：

| 实体 | 说明 | 示例 |
|---|---|---|
| University | 学校根组织 | TTP Academy |
| Faculty | 学院 | 信息工程学院、计算机学院 |
| Department | 系/专业归属单位 | 网络空间安全系、软件工程系 |
| Cohort | 入学年级 | 2026 级 |
| Class | 行政班级 | 网安 2601 班 |
| StaffDepartment | 行政/服务部门 | 招生办、财务处、图书馆、后勤处 |
| Course | 教学课程 | Web 安全基础 |
| Section | 某学期具体教学班 | Web 安全基础 2026 秋季 1 班 |

组织树允许扩展，但不要在第一期引入复杂的任意层级组织引擎。学院、专业、年级、班级的常见关系足够支撑初期业务。

## 3. 用户类型

用户类型用于描述人员属性，不应直接等于授权角色。

| 用户类型 | 常见组织关系 | 可参与业务 |
|---|---|---|
| Applicant / 新生 | 录取批次、拟入学院 | 迎新、身份激活 |
| Student / 学生 | 学院、专业、年级、班级 | 教务、图书馆、论坛、校园卡 |
| Teacher / 教师 | 所属学院/系 | 教学、成绩、课程管理 |
| Counselor / 辅导员 | 一个或多个学院/年级 | 学生资料审核、学生事务 |
| Librarian / 图书馆员 | 图书馆部门 | 馆藏、借阅管理 |
| Finance Staff / 财务 | 财务部门 | 订单、缴费、退款审核 |
| Facilities Staff / 后勤 | 后勤部门 | 宿舍、设备、维修工单 |
| Support Staff / 服务台 | 信息化服务部门 | 账号支持、服务请求 |
| Administrator / 管理员 | 学校或指定管理单位 | 平台配置、账号与组织管理 |

一个用户可以具有多种业务身份，例如教师同时担任班主任；不应为每个身份复制一套账号。

## 4. 最小数据模型

建议先使用关系型表，不使用复杂的动态权限 DSL。

### 4.1 身份与认证

- `users`: `id`, `username`, `display_name`, `email`, `status`, `created_at`
- `user_credentials`: `id`, `user_id`, `credential_type`, `secret_hash`, `created_at`, `rotated_at`
- `external_identities`: `id`, `user_id`, `issuer`, `subject`, `created_at`; 对 `(issuer, subject)` 建唯一约束
- `mfa_factors`: `id`, `user_id`, `factor_type`, `status`, `created_at`
- `user_sessions`: 由 IDP 自己管理；保存不可逆 Session 标识摘要、创建/过期/撤销时间

密码、OTP、恢复码等秘密不得明文保存。业务应用不得直接读取 IDP 密码表。

### 4.2 组织与成员关系

- `organizations`: `id`, `parent_id`, `org_type`, `code`, `name`, `status`
- `memberships`: `id`, `user_id`, `organization_id`, `membership_type`, `valid_from`, `valid_until`, `status`
- `student_profiles`: `user_id`, `student_number`, `cohort_id`, `class_id`, `major_id`
- `staff_profiles`: `user_id`, `employee_number`, `primary_department_id`

组织归属可随学籍、任职和调动变化；认证 Subject 不应因学院或专业变更而改变。

### 4.3 角色与授权

第一期采用简单的 RBAC + 资源归属检查：

- `roles`: 角色定义，例如 `student`, `teacher`, `counselor`, `librarian`, `finance_staff`, `facilities_staff`, `support_staff`, `school_admin`
- `permissions`: 权限定义，例如 `course.grade.read`, `course.grade.update`, `library.loan.manage`
- `role_permissions`: 角色与权限的映射
- `user_role_assignments`: `user_id`, `role_id`, `scope_type`, `scope_id`, `valid_from`, `valid_until`

关键点：角色分配必须带范围。教师在 Course A 是教师，不意味着他在 Course B 也有教师权限。辅导员属于学院 A，不应读取学院 B 的学生资料。

业务对象还要执行对象级检查，例如：

- 当前用户是否是该课程的教师；
- 学生是否属于该课程教学班；
- 维修工单是否属于该学生或授权维修范围；
- 订单是否属于当前用户；
- 图书馆员是否具有该馆藏分馆的管理范围。

不要只根据客户端传来的 `role`、`user_id`、`department_id` 或隐藏字段作授权判断。

## 5. OIDC 身份映射规则

IDP 对每个 RP 提供稳定的 `sub`。RP 使用 `(iss, sub)` 作为外部身份键映射本地账户。

- 不以 email 作为唯一身份键；邮箱可能变更或未验证。
- 不以用户名、学号或考生号作为 OIDC Subject；这些标识可能按业务规则变更或公开。
- 不允许 RP 在未验证用户控制权的情况下，把已有本地账号自动链接到一个新 OIDC Subject。
- Token 中的 `role` 或 `groups` 只能作为受信任的身份声明输入，不能替代 RP 自己的资源授权。
- IDP 禁用账号、撤销会话后，RP 的会话失效策略必须明确；不能宣称 JWT 自包含就能自动即时全局撤销。

建议 ID Token 的最小身份声明：`iss`, `sub`, `aud`, `exp`, `iat`, `nonce`。姓名、邮箱等资料按最小披露原则按需提供。

## 6. 典型业务权限示例

| 操作 | 身份/角色 | 额外范围条件 |
|---|---|---|
| 查看自己的成绩 | Student | 成绩记录属于当前 Subject 映射用户 |
| 修改课程成绩 | Teacher | 该教师被分配到成绩所属教学班，且操作处于允许状态 |
| 审核新生资料 | Counselor | 新生属于该辅导员负责的学院/批次 |
| 管理图书借阅 | Librarian | 借阅记录属于其授权图书馆范围 |
| 处理维修单 | Facilities Staff | 工单属于其负责的校区/楼宇或已分派给本人 |
| 处理缴费订单 | Finance Staff | 订单属于学校财务业务范围，关键操作留审计 |
| 管理全校组织 | School Admin | 明确授予学校级组织管理权限 |

## 7. 生命周期

至少区分：

1. 录取待激活；
2. 正常在校；
3. 休学/暂时冻结；
4. 毕业/离校；
5. 停用/封禁；
6. 工作人员任职中、离职或调岗。

状态变更影响哪些应用、Session 和业务权限必须定义清楚。毕业不等于删除历史成绩；离职不等于删除审计记录。

## 8. 第一阶段不做

- 不做复杂 ABAC 策略语言；
- 不做任意深度组织树管理器；
- 不做跨学校联邦身份；
- 不做真实学生数据导入；
- 不把每个业务系统的全部角色都塞入 ID Token；
- 不把管理员、教师、辅导员合并成一个超级用户角色。

## 9. 验收条件

- 同一用户能关联多个组织成员关系和多个范围角色；
- Subject 与学校业务编号相互独立；
- 教师、辅导员等角色的范围授权可被正向和负向测试；
- 学生不能通过替换对象 ID 读取他人记录；
- RP 不接受未验证或错误 Issuer / Subject 映射；
- 用户状态变更后，IDP 与 RP 会话处理行为符合已定义策略。
