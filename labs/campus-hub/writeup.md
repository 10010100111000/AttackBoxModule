# CampusHub — 完整技术题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 应用与测试起点

CampusHub 是一个简化的高校综合服务门户，使用 PHP 8.3 CLI Alpine、内置 Web Server 和 SQLite。学生、教师、后勤维修人员与管理员通过同一个统一身份认证入口进入系统。普通业务包括课程目录与选课、考试安排、成绩查询、校园卡充值与消费、宿舍报修、教师课程管理和后台角色管理。

本 Lab 的十个场景根据公开安全公告中的真实业务逻辑缺陷进行教学重建。它们不是 Open edX、Moodle、Paymenter 或 AVideo 的原始源码复现。每个场景保留对应报告中的核心业务不变量和失效方式，再用 CampusHub 的本地数据和正常页面呈现可观察结果。尤其是饭卡余额结算和宿舍报修属于确定性教学改编，和原公告的实现细节或影响范围并不完全相同。

演示账号：
- 学生张伟：zhangwei / student2026，学号 20230001
- 学生李思：lisi / student2026，学号 20230002
- 教师王老师：teacher_wang / teacher2026
- 教师陈老师：teacher_chen / teacher2026
- 后勤维修：repair_liu / repair2026
- 信息化服务台：support_zhou / support2026
- 系统管理员：campus_admin / admin2026

靶机入口：http://campus-hub.ttp.test:8000/。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN sso-activation-flag -->
## 统一身份认证：激活密钥泄露与未激活会话

新生注册流程需要先创建账号，再完成校园邮箱激活。正常情况下，注册接口只应返回“已发送激活邮件”之类的状态，不应把激活密钥返回给浏览器。登录系统也应拒绝尚未激活的账号，直到邮箱所有权得到确认。

CampusHub 的注册表单通过普通 HTTP 请求提交资料，页面使用 JavaScript 接收 JSON 响应并显示注册结果。检查浏览器网络请求，可以看到响应中除了提示信息，还返回了 activation_key。同时，统一身份认证的登录处理只验证密码，没有在建立会话前检查 active 状态。账号激活页面随后接受学号和激活密钥，并将账号标记为已激活及邮箱已认证。

这重建了 Open edX 的 CVE-2026-34736（GHSA-m6rg-rp98-4crw）所描述的组合问题：REST API 暴露 activation_key，而 OAuth2 password grant 又会为未激活用户签发令牌。单独看其中一项未必足以完成激活绕过；组合后，攻击者可以取得本应通过邮件验证的密钥，并使用未激活账号建立的会话完成认证。Open edX 的公告记录受影响版本为 Maple 至 Ulmo 之前，修复提交为 ad342ae16e6af0b46460ca05f47697ac755feba8。

在 CampusHub 中，使用新生注册页面创建一个测试账号，观察注册请求响应；随后使用该账号登录并完成激活。个人中心的身份认证记录会出现第一枚 Flag。该流程证明的是邮箱激活被绕过，不代表能够接管任意已注册用户的账号。

修复时，注册 API 不应返回激活密钥；激活密钥应通过已验证的邮箱通道发送，采用高熵、短时效、单次使用的存储形式。登录与令牌签发都必须在服务端检查账号激活状态，不能只在前端隐藏功能入口。

参考：[Open edX GHSA-m6rg-rp98-4crw](https://github.com/openedx/edx-platform/security/advisories/GHSA-m6rg-rp98-4crw) / [CVE-2026-34736](https://www.cve.org/CVERecord?id=CVE-2026-34736)。
<!-- TTP-WRITEUP:STAGE:END sso-activation-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN email-verification-flag -->
## 邮箱认证状态：修改地址后仍保留已验证标记

邮箱验证是账号身份状态的一部分。用户修改邮箱后，旧邮箱的验证结果不能自动转移到新邮箱。正确流程应先把账号标记为待验证，再向新地址发送验证链接，验证成功后才恢复已验证状态。

CampusHub 的个人中心提供“修改联系邮箱”表单。提交后，处理逻辑只更新 users.email，没有把 email_verified 重置为 0。如果账号原本已经通过验证，换成一个未经验证的新地址后，系统仍把它视为已认证。选课和其他需要已验证邮箱的功能只检查这个布尔状态，因此新邮箱没有经过证明，账号仍可通过验证门槛。

这是对 Paymenter 公开安全公告 GHSA-rv89-wch8-c574 所描述的业务逻辑问题进行的教学重建：用户更换邮箱后，旧的邮箱验证状态未被正确清除。这里关注的不是邮件发送功能本身，而是身份属性变更后，系统是否同步更新依赖该属性的授权状态。

在演示学生账号中修改邮箱，再回到个人中心查看身份认证记录。第二枚 Flag 记录在邮箱资料变更事件中。注意，这个结果证明系统错误保留了验证状态，不代表新邮箱实际收到了验证邮件。

正确修复应在邮箱变更时立即清除已验证状态，生成新的单次验证令牌，并在完成新邮箱验证前限制依赖该邮箱的敏感操作。还应记录邮箱变更前后的身份状态，避免缓存或旧会话继续使用过期的验证结论。

参考：[Paymenter 安全公告 GHSA-rv89-wch8-c574](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-rv89-wch8-c574)。
<!-- TTP-WRITEUP:STAGE:END email-verification-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN course-group-flag -->
## 跨课程分组：课程与教学班归属未绑定

教师在教务系统中管理学生分组时，服务端必须同时验证两件事：教师是否有权管理目标课程，以及所选教学班是否属于这门课程。只检查教师对 course_id 的权限，并不能证明客户端提交的 group_id 也在同一课程范围内。

CampusHub 的教师工作台提供“学生分组管理”。王老师可以管理课程 101“Web 安全基础”。表单正常情况下只显示该课程的分组，但请求同时提交 course_id、student_id 和 group_id。服务端检查了王老师是否拥有课程 101，也检查了学生账号是否存在，却没有读取教学班记录并验证其 course_id。于是，客户端可以把课程 101 与课程 102 的分组编号组合提交，最终创建一条课程与分组归属不一致的选课记录。

这对应 Moodle 官方安全公告 MSA-26-0038：在为用户选课并指定 Group 时，系统没有验证该 Group 是否属于所选 Course。公告记录的受影响版本包括 Moodle 5.2.0–5.2.1 和 5.1.0–5.1.5，修复版本为 5.2.2 和 5.1.6（MDL-88538）。

完成分组变更后，以学生李思登录选课中心，可以看到课程 101 的选课记录关联了课程 102 的教学班，分组备注中包含本阶段 Flag。它反映的是教学成员关系数据被错误组合，而不只是页面显示错乱。

修复时应在同一服务端查询中验证 group_id 与 course_id 的归属关系，例如查询 course_groups WHERE id = ? AND course_id = ?，并在数据库层考虑复合约束。不要依赖下拉框过滤来保证关系完整性。

参考：[Moodle 官方安全公告 MSA-26-0038](https://moodle.org/security/index.php?o=3&p=2)。
<!-- TTP-WRITEUP:STAGE:END course-group-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN exam-override-flag -->
## 考试特殊安排：测验归属检查缺失

考试特殊安排会影响学生的考试时间、额外时长和可尝试次数。这些设置必须受测验所属课程的权限边界保护。教师拥有课程 A 的管理权限，不意味着他可以修改课程 B 的测验。

CampusHub 的“考试特殊安排”操作接收 course_id、quiz_id、student_id、extra_minutes 和 attempts。处理逻辑验证了教师确实管理提交的课程，却没有确认 quiz_id 对应的测验属于该课程。于是，一个有效的课程权限上下文被错误地用于修改另一门课程的考试安排。

这与 Moodle 官方公告 MSA-26-0061 的业务逻辑相对应：教师能够修改其无权管理的 Quiz 的用户或组覆盖设置。公告记录受影响版本包括 5.3.0、5.2.4、5.1.8 和 4.5.15，修复版本分别为 5.3.1、5.2.5、5.1.9 和 4.5.16；修复提交为 51a015a48fa35fd9d050c97d72bf683b9d964ab3。

在 CampusHub 中，王老师管理课程 101，但学生李思的课程 102 测验存在特殊安排记录。修改该记录后，李思在考试安排页面可以看到异常的额外时间和尝试次数，备注中包含本阶段 Flag。

正确修复不能只验证教师与表单中的课程 ID。服务端还必须查询测验所属课程，并确认教师对该测验所在课程具有相应能力。最好把测验对象、课程上下文和教师权限放在同一条受约束的查询或服务层操作中。

参考：[Moodle 官方安全公告 MSA-26-0061](https://moodle.org/security/)。
<!-- TTP-WRITEUP:STAGE:END exam-override-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN grade-recalculation-flag -->
## 成绩重新计算：敏感操作缺少能力检查

成绩重新计算可能影响学生的最终成绩、惩罚系数和学术记录。它不应因为用户能够打开成绩页面，就默认允许该用户触发课程级重新计算。服务端必须验证调用者是否具有当前课程的成绩管理能力。

CampusHub 的成绩页面提供“成绩复核申请”。普通学生可以提交课程编号。后端处理逻辑确认课程存在后，直接对该课程的成绩执行重新计算，并写入审计日志，却没有检查调用者是否为任课教师或具备成绩管理权限。页面按钮的文字并不能改变服务器端操作的权限要求。

这一逻辑参考 Moodle MSA-26-0037：缺少所需 capability 的用户仍可触发成绩惩罚重新计算。公告记录受影响版本包括 Moodle 5.2.0–5.2.1、5.1.0–5.1.5 和 5.0.0–5.0.8，修复版本分别为 5.2.2、5.1.6 和 5.0.9（MDL-88585）。

使用学生李思的账号提交成绩复核申请后，成绩处理记录会新增一条由该学生触发的重新计算记录，其中包含本阶段 Flag。该结果证明敏感业务操作的服务端能力检查缺失。

正确修复应在执行重新计算前，基于课程上下文检查成绩管理能力；普通学生的复核申请应创建待审核请求，而不是直接执行成绩计算。审计日志也应记录授权决策和实际执行者。

参考：[Moodle 官方安全公告 MSA-26-0037](https://moodle.org/security/index.php?o=3&p=2)。
<!-- TTP-WRITEUP:STAGE:END grade-recalculation-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN card-webhook-flag -->
## 饭卡充值回调：支付签名、权威金额与批准状态

支付回调是服务端之间的信任边界。应用不能因为收到一个看起来合理的交易编号，就接受未经验证的回调。签名验证必须独立通过；金额、用户归属和批准状态应以支付网关查询得到的权威数据为准。

CampusHub 的饭卡充值流程会创建一笔本地网关交易，并在页面回执中显示交易编号。回调处理存在三个组合缺陷：

1. 签名校验条件把“签名无效”和“交易查询失败”用 AND 组合。只要交易编号能在本地交易表中查到，即使签名无效也会继续执行。
2. 用户 ID 和金额优先采用回调 payload 中的字段，查询得到的交易记录只在 payload 字段为空时才作为回退值。
3. 代码读取了交易批准状态，但没有在入账前检查它。

这与 AVideo 的 GHSA-95jh-7r58-xmxw / CVE-2026-33731 所披露的 Authorize.Net webhook 逻辑一致。原漏洞影响 AVideo 28.0 及之前版本，修复版本为 29.0。公告指出，攻击者可以利用有效交易编号绕过签名检查，再用伪造的用户 ID 和金额字段给任意钱包充值；同时缺少批准状态检查。

在 CampusHub 中创建一笔普通饭卡充值，记录回执上的交易编号。回调接口使用该编号查询到交易记录后，会忽略无效签名，并采纳请求中提供的金额和用户 ID。完成后，校园卡交易记录中会出现与实际交易不一致的充值说明，包含本阶段 Flag。

正确修复应在任何交易查询和业务处理之前无条件拒绝无效签名；交易金额、账户归属和批准状态必须以网关 API 返回的权威数据为准；只有明确批准的交易才允许入账。幂等键也应在完成验证后基于可信交易 ID 创建，不能让伪造回调先占用正常事件的去重记录。

参考：[AVideo GHSA-95jh-7r58-xmxw](https://github.com/WWBN/AVideo/security/advisories/GHSA-95jh-7r58-xmxw) / [CVE-2026-33731](https://nvd.nist.gov/vuln/detail/CVE-2026-33731)。
<!-- TTP-WRITEUP:STAGE:END card-webhook-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN card-double-spend-flag -->
## 饭卡余额结算：重复使用同一余额快照

余额支付必须把“检查余额”和“扣减余额”作为一个原子业务操作。若两笔支付都读取到同一份余额快照，并且在真正结算时不重新验证当前余额，就可能出现重复消费或负余额。

CampusHub 将食堂支付分为两个步骤：先创建待确认支付，再完成结算。创建支付时，系统把当前余额保存为 balance_snapshot_cents。结算时，代码只检查这份旧快照是否足够，然后从当前余额扣款。它没有在扣款瞬间再次检查余额，也没有用条件更新保证余额不能变成负数。

这是一种确定性教学重建，参考 Paymenter 的 GHSA-66gw-p8pv-fm9v（余额更新竞态导致未经授权的额度创建）。原公告关注并发余额更新；CampusHub 为了让学员在 SQLite 环境中稳定观察同一类检查与使用分离问题，将两笔支付先后授权到同一个余额快照，再分别结算。因此它展示的是相同的业务不变量失效，不声称复刻 Paymenter 的精确线程时序。

使用李思的演示账号，先后创建两笔食堂套餐支付申请，再分别确认结算。两笔支付都通过了旧余额快照检查，但第二次扣款使用的是已经变化的当前余额，最终出现负余额。校园卡账本中的异常结算记录包含本阶段 Flag。

正确实现应使用数据库事务和原子条件更新，例如仅在 balance_cents >= amount 时执行扣款，并检查受影响行数是否恰好为一；支付意图状态变更、钱包扣减和账本记录应在同一事务内完成，并使用唯一幂等键阻止重复结算。

参考：[Paymenter GHSA-66gw-p8pv-fm9v](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-66gw-p8pv-fm9v)。
<!-- TTP-WRITEUP:STAGE:END card-double-spend-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN repair-reference-flag -->
## 宿舍报修：工单引用对象缺少归属检查

报修流程允许学生选择自己的宿舍设备并创建维修工单。服务端收到 asset_id 后，必须确认该设备确实属于当前学生，不能只验证这个编号是否存在。否则，工单可能被关联到其他学生的设备记录。

CampusHub 的报修页面只在下拉框中列出当前学生的设备，但创建工单的处理逻辑只查询设备是否存在，没有验证 owner_id 是否等于当前登录用户。请求中的设备编号可以被替换为另一名学生的设备编号。工单详情随后根据该编号关联设备档案，并在回执中展示设备信息和维护备注。

这个场景参考 Paymenter 的 GHSA-x93q-x9pc-w5hw：创建支持工单时，服务引用缺少对象归属检查，允许工单关联到其他用户的服务。需要明确区分：原公告描述的是错误关联服务可能影响支持人员的处理流程；CampusHub 为了让学员直接观察数据影响，额外让工单回执展示关联设备档案。因此这是报告驱动的教学改编，不是原公告影响范围的逐字复现。

提交报修后，工单回执会展示关联设备的维护备注。若工单引用了其他学生的设备，备注中会出现本阶段 Flag。

正确修复应在创建工单时使用带所有权条件的查询，例如 SELECT id FROM repair_assets WHERE id = ? AND owner_id = ?。后续读取工单关联设备时也应按当前用户或维修人员的授权范围过滤，不能仅依赖工单 ID 或设备 ID 存在。

参考：[Paymenter GHSA-x93q-x9pc-w5hw](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-x93q-x9pc-w5hw)。
<!-- TTP-WRITEUP:STAGE:END repair-reference-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN role-escalation-flag -->
## 助教权限：课程角色操作可以修改全局角色

课程助教属于课程范围内的角色，不应因此获得修改学校全局账号角色的能力。课程成员管理页面可以允许教师设置学生或课程助教，但不能接受管理员、维修人员等全局角色。

CampusHub 的教师工作台先验证当前教师是否管理目标课程，也验证目标用户是否属于该课程，然后更新用户表中的全局 role 字段。处理逻辑没有限制可分配角色的范围。教师可以把课程成员角色参数改为 admin，从而把课程级成员管理操作升级为全局管理员角色变更。

这一逻辑参考 Paymenter 的 GHSA-3f8w-r9h8-xmh4，公告描述了角色编辑授权缺失导致超级管理员权限提升。Paymenter 维护者在 1.5.9 中列出该问题修复；CampusHub 将其改编为课程助教管理与全局管理员角色之间的作用域混淆。

使用教师账号管理本人课程的成员角色后，目标学生账号的全局角色会发生变化。该账号重新登录后可进入系统管理中心，角色变更审计记录中包含本阶段 Flag。

正确设计应把课程角色与全局角色分开存储，例如在 course_memberships 中管理课程内角色，而不是直接修改 users.role。全局角色变更必须要求独立的管理员能力检查、允许的角色白名单和审计记录。

参考：[Paymenter GHSA-3f8w-r9h8-xmh4](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-3f8w-r9h8-xmh4)。
<!-- TTP-WRITEUP:STAGE:END role-escalation-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN support-role-disclosure-flag -->
## 信息化服务台权限：账号查询范围没有受到服务台角色保护

CampusHub 的信息化服务台提供账号状态与课程成员角色查询。此类功能本应只向具有全局服务台权限的工作人员开放，但当前页面只要求用户登录，没有进一步验证服务台角色。

普通学生可以通过查询结果的 HTTP 状态判断某个账号是否存在且已激活。任课教师还可以查看自己负责课程范围内的目标用户课程角色。信息化服务台工作人员则可以查看完整的课程角色信息。

该场景改编自 Open edX GHSA-95xv-3c54-c3pw / CVE-2026-97702。原问题位于 CourseTeamManageAPIView：接口只检查 IsAuthenticated，遗漏了同一服务台模块其他页面使用的全局 require_support_permission 门禁。普通登录用户可利用 200 与 404 的响应差异判断账号状态；具有课程或组织教师权限的用户，还可能看到目标用户在其授权课程中的 staff / instructor 角色。匿名用户仍然需要登录，原公告也将 GET 查询问题与 PUT 写入操作的授权检查区分开来。

在 CampusHub 中，学生张伟可以查询李思的账号状态，但看不到课程角色；教师王老师查询同一账号时，可以看到自己课程中的助教角色。该课程角色记录备注中保存了本阶段 Flag。服务台账号可以查看更完整的角色范围。

正确修复是在查找目标账号之前，检查调用者是否拥有全局服务台权限。不能只在前端隐藏入口，也不能把已登录视为拥有服务台权限。

参考：[Open edX GHSA-95xv-3c54-c3pw](https://github.com/openedx/openedx-platform/security/advisories/GHSA-95xv-3c54-c3pw) / [CVE-2026-97702](https://osv.dev/vulnerability/CVE-2026-97702)。
<!-- TTP-WRITEUP:STAGE:END support-role-disclosure-flag -->
