# CampusHub 第二阶段研究计划

**状态：** 0.2.0 的信息化服务台场景已实现并通过十场景 HTTP E2E、普通页面导航及重启持久化 CI；其他候选尚未实现。人工页面与安全复核仍待完成。  
**原则：** 先核对原始安全公告和受影响代码，再决定是否改编。只保留能落在高校真实业务流程中的独立漏洞逻辑，不为增加 Flag 数量而堆砌相似漏洞。

**完整覆盖基线：** [CampusHub Business Logic Vulnerability Coverage Matrix](BUSINESS_LOGIC_COVERAGE.md)。该矩阵是漏洞分类、当前覆盖状态、后续研究优先级、业务模块与验收标准的长期索引；本 ROADMAP 记录具体候选与研究进度。

## 1. 已确认的第一阶段边界

当前第一阶段已扩展至 10 个 Challenge，包含：
- 统一身份认证、邮箱认证状态；
- 选课分组、考试特殊安排、成绩重新计算；
- 校园卡充值回调、余额结算；
- 宿舍报修对象归属；
- 教师课程成员角色作用域。

第二阶段应补充不同业务不变量，例如服务台权限、优惠券适用范围、财务调整授权、账单归属和退款流程，而不是再做一遍普通 IDOR 或普通余额竞态。

## 2. 候选 Challenge

| 优先级 | 高校业务模块 | 公开来源 | 拟研究的业务不变量 | 研究状态 |
|---|---|---|---|---|
| 已实现 | 信息化服务台 / 账号与课程角色查询 | [Open edX GHSA-95xv-3c54-c3pw](https://github.com/openedx/edx-platform/security/advisories/GHSA-95xv-3c54-c3pw) | 服务台接口除了登录，还必须检查全局 support 权限；不能让普通学生枚举账号，也不能让普通教师读取任意目标用户的课程角色 | CampusHub 0.2.0 已实现，CI 验收通过；人工复核待完成 |
| P1 | 校园餐券 / 学期套餐续费 | [Paymenter GHSA-3w38-hv8f-f6m3](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-3w38-hv8f-f6m3) | “首期优惠”只能作用于首次账单；续费必须重新按优惠适用范围计算，不能沿用首期折扣 | 已确认公告标题和修复版本变更；实现前需继续核对原始公告细节 |
| P1 | 财务中心 / 学生饭卡余额调整 | [Paymenter GHSA-jcmx-8h5f-9qwh](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-jcmx-8h5f-9qwh) | 受限财务人员的业务权限不能被误认为拥有任意客户余额修改权限；必须检查目标账户范围和操作能力 | 已确认公告标题；实现前需核对原始授权条件 |
| P1 | 学费账单 / 发票管理 | [Paymenter GHSA-h4x8-v7vh-37h6](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-h4x8-v7vh-37h6) | 管理界面中的修改操作仍必须验证账单或服务的实际所有者，不能只检查调用者是否能进入管理页面 | 已确认公告标题；该公告在 GitHub 页面显示为维护者发布，需核对原始细节和审核状态 |
| P2 | 教务 API / 关联对象扩展 | [Paymenter GHSA-5c5c-cjjj-m6mr](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-5c5c-cjjj-m6mr) | API 的 include / relationship 扩展不能绕过关联对象原本的访问控制 | 已确认公告标题；需核对哪些关系字段可被越权读取 |
| P2 | 校园套餐降级 / 费用退款 | [Paymenter GHSA-5gmm-hjfj-8ff7](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-5gmm-hjfj-8ff7) | 一次套餐降级只能退款一次；资格检查、退款入账和状态变更必须位于同一个事务或具备幂等保护 | 技术细节已核对；需与第一阶段饭卡余额竞态保持不同业务场景 |
| P3 | 新生服务组件 / 确认操作分派 | [Paymenter GHSA-prhx-9q2h-ph2x](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-prhx-9q2h-ph2x) | 客户端不能传入任意公开方法名，让通用确认处理器调用组件上的任意方法或覆盖受保护属性 | 技术细节已核对；只有能自然融入业务页面时才实现 |

## 3. 来源与改编约束

### Open edX 服务台权限

GHSA-95xv-3c54-c3pw 描述的是 manage_course_team 支持接口遗漏了其他同类服务台页面使用的全局 support 权限门禁。普通登录用户可以利用接口的 200/404 差异枚举账号；具有课程或组织教师角色的用户还可能看到目标用户在其可访问课程中的 staff / instructor 角色信息。

CampusHub 0.2.0 已将其改编为“信息化服务台”接口：
- 普通学生可触发账号存在性查询（HTTP E2E 已通过）；
- 任课教师可额外看到自己课程范围内的目标用户角色（课程角色记录中的 Flag 已通过 E2E 验证）；
- 服务台专属角色才应有权使用完整查询功能；
- 结果应来自真实用户和课程角色记录，而不是模拟返回值。

### Paymenter 财务与套餐业务

Paymenter 的优惠券、余额和账单场景应保留原公告所描述的业务边界：
- 首期优惠与续费优惠必须区分；
- 财务人员的受限权限与全局账户管理权限必须区分；
- 账单、服务和账户的所有权关系必须由服务端校验；
- 退款应有单次状态迁移和幂等保证。

GHSA-5gmm-hjfj-8ff7 已明确描述套餐降级流程中，未使用事务或行锁的资格检查与后续退款之间存在竞态，可导致同一降级操作多次退款。若实现，应该改编成校园网络套餐或宿舍服务套餐的降级退款，而不是再复制饭卡支付的旧余额快照场景。

## 4. 实现门槛

每个候选在进入开发前都必须完成：
1. 阅读原始 GitHub Security Advisory，确认影响、权限前提、修复版本和具体业务状态。
2. 找到对应的原始代码路径或维护者修复提交；只有标题或二手摘要时不能声称“复现了原漏洞”。
3. 明确 CampusHub 中的角色、对象、状态迁移和预期影响。
4. 在同一个 PHP + SQLite 应用中实现正常业务流程和缺陷路径。
5. 为每个独立 Challenge 分配固定 Flag，并把 Flag 写入正常业务记录。
6. 增加玩家侧 HTTP E2E、负向授权测试和重启持久化检查。

## 5. 继续遵守的技术约束

- 不引入大型前端框架或 PHP 全栈框架。
- 不拆成多个独立靶场服务；继续使用一个 PHP 应用、一个 SQLite 数据库和一个 Docker 镜像。
- 页面以简体中文为主，业务操作可正常使用。
- 真实漏洞逻辑优先；如果原漏洞依赖特定框架机制，必须说明这是报告驱动的教学改编，不能宣称为原始代码复现。
- 保持每个阶段可独立放 Flag；多个漏洞可以在同一个业务模块中形成连续路径。
- 不在研究完成前创建额外 PR；先把同一批内容做完整，再统一验收和提交。
