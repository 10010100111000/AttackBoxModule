# CampusHub 第二阶段研究计划

**状态：** 0.2.0 十个业务场景 CI 已通过；Campus SSO 0.1 已实现并通过完整 CI。人工页面与安全复核仍待完成；SSO 故意漏洞 Challenge 和跨技术栈 SSO 尚未实现。商城交易研究已完成。新生迎新独立 Node.js 应用 0.1.0 基础实现已通过 HTTP、OTP、桌面与 390px 移动 Chromium 和重启持久化 CI；0.2.0 可预测默认凭据 Challenge 已通过独立 HTTP、OTP、桌面 Chromium 和重启持久化 CI #47634209206；0.3.0 手机号验证身份绑定 Challenge 已实现；CI #47696780067 通过扩展静态约束、OTP Session 隔离单元测试、第一题私有通知 Flag HTTP、普通业务、工作人员角色边界、辅导员学院名单隔离、财务/现场报到名单拒绝、桌面 Chromium、学生与工作人员 390px 移动页面和重启持久化。第二题完整玩家路径 E2E、人工安全复核与跨技术栈 OIDC 尚未交付。长期应用允许 PHP、Python、Node.js 多技术栈。  
**原则：** 先核对原始安全公告和受影响代码，再决定是否改编。只保留能落在高校真实业务流程中的独立漏洞逻辑，不为增加 Flag 数量而堆砌相似漏洞。

**完整覆盖基线：** [CampusHub Business Logic Vulnerability Coverage Matrix](BUSINESS_LOGIC_COVERAGE.md)。

**应用架构基线：** [数字校园业务规划](DIGITAL_CAMPUS_PLAN.md) 与 [多技术栈与开源项目引用策略](IMPLEMENTATION_POLICY.md)。

**迎新业务研究：** [ORIENTATION_SYSTEM_RESEARCH.md](ORIENTATION_SYSTEM_RESEARCH.md)。已核对中国高校官方迎新指南；迎新账号和初始密码并无统一标准。Campus Orientation 已实现可预测默认凭据 Challenge；第二道手机号验证身份绑定 Challenge 已实现，完整跨账号玩家链仍待 E2E。

**开源项目评估结论：** 不直接移植旧 JSP 迎新系统；自建 Node.js + Express + SQLite 小型应用更快。开源项目只参考业务流程、角色和数据模型。正常网上预报到、工作人员审核和第一道可预测默认凭据 Challenge 已实现；当前重点是完成第二道手机号验证身份绑定 Challenge 的完整玩家侧验收。

**本轮研究文档：** [校园商城与交易系统研究](COMMERCE_RESEARCH.md)。已核对 Paymenter、Sylius、Vendure、Craft Commerce 的真实公告/修复差异，并结合 OWASP 与 PortSwigger 案例确定第一轮业务模型、漏洞候选和并发验收方式。

**身份架构研究：** [CampusHub SSO 设计与漏洞研究](SSO_DESIGN.md)。已确定 Campus IDP + Academic / Finance / Housing / Support 等逻辑 SP 的轻量授权码架构，以及首批 SSO 漏洞候选。

### Campus SSO 0.1 实现状态（2026-12-06）

- [x] Campus IDP 中心登录会话。
- [x] Academic、Finance、Housing、Support、Admin 五个逻辑 SP。
- [x] 每个 SP 独立 PHP Session Cookie 与数据库会话记录。
- [x] 短时授权码（60 秒）、单次兑换、精确回调 URI 匹配。
- [x] State、Nonce、PKCE S256。
- [x] 首次访问 SP 自动跳转 IDP；已有 IDP 会话时跨 SP 免重复登录。
- [x] SP Local Logout 仅撤销当前 SP 会话。
- [x] IDP Global Logout 撤销中心会话及关联的所有 SP 会话。
- [x] E2E：跨 SP 会话隔离、授权码重放拒绝、本地/全局登出。
- [x] 原有十个业务场景及容器重启持久化回归通过。
- CI：<https://github.com/10010100111000/AttackBoxModule/actions/runs/47573119422>
- 结果：<badge>PASS</badge>；镜像 116,880,827 bytes，运行内存 14.59 MiB / 384 MiB，1 PID。

**实现边界：** 这是同一 PHP + SQLite + 单容器中的逻辑 SP，不是独立进程/Origin 的跨技术栈 SSO；授权码流程用于教学，明确不宣称符合 OAuth 2.0 / OIDC。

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
4. 在合适的业务应用中实现正常流程和缺陷路径；当前 CampusHub 既有模块继续使用 PHP + SQLite，新应用可以选择 Python 或 Node.js。
5. 为每个独立 Challenge 分配固定 Flag，并把 Flag 写入正常业务记录。
6. 增加玩家侧 HTTP E2E、负向授权测试和重启持久化检查。

## 5. 校园商城与交易系统第一轮研究（2026-12-06）

详细来源、代码修复证据、业务模型、SQLite 并发约束和 E2E 验收矩阵见 [COMMERCE_RESEARCH.md](COMMERCE_RESEARCH.md)。

**已完成研究，未开始实现：**
- 购物车价格与数量篡改（OWASP WSTG / PortSwigger）。
- 购物车变更后优惠资格未重算（PortSwigger）。
- 首期优惠错误地延续到续费（Paymenter GHSA-3w38-hv8f-f6m3，已核对 v1.5.8→v1.5.9 的实际源码修复）。
- 单次优惠券使用次数并发绕过（Sylius CVE-2026-31824）。
- 库存超卖（Vendure GHSA-8ghm-q833-cmgp；SQLite 需使用条件原子更新，不能照搬行级锁）。
- 套餐 checkout 配置参数注入（Paymenter CVE-2026-47198）。

**暂缓到后续批次：**
- 财务后台受限角色余额修改、账单/服务所有权上下文、API relationship include、支付捕获订单绑定。
- 服务降级重复退款暂不优先，因为与 0.2.0 的钱包双重消费以及本轮并发优惠券场景有部分竞态教学重叠；如后续纳入，必须明确不同根因和影响。

**实施前置条件：**
1. 先把商品、SKU、购物车、订单、库存和优惠规则的正常业务做完整。
2. 保持 PHP + SQLite + 单容器；不引入大型框架或独立商城服务。
3. 真实并发测试必须启动多个 HTTP worker 和独立会话；单 worker 内置服务器的串行请求不能证明竞态。
4. SQLite 不支持行级 `SELECT FOR UPDATE`，优先采用条件原子 UPDATE、唯一约束和事务。
5. 不创建假支付网关或仅返回 Flag 的伪接口；支付/退款必须有真实订单、交易和账本状态。
6. 本轮研究文档不是已实现 Challenge；完成玩家侧 E2E 和负向/状态断言前不得更新为“已实现”。

## 6. 继续遵守的技术约束

- 当前 CampusHub PHP 应用保留现有 PHP 8.3 + SQLite + 单镜像实现，不为多技术栈而重写。
- 新增独立业务应用可选择 PHP、Python 或 Node.js；一个业务应用一个清晰的 Docker 部署单元。
- 一个 Lab 在确有跨应用/跨栈教学价值时可以包含多个互联容器；不默认引入 Kubernetes、Service Mesh 或大型基础设施。
- 小型开源项目可作为源码/流程参考；大型图书馆、教务和门户项目优先抽取业务模型、角色与权限体系，由 TTP 轻量实现。
- 代码复用前检查 LICENSE；无明确许可的项目只作业务参考，不复制源码。
- 基础设施漏洞必须依赖真实运行时、框架、Web Server、依赖或容器配置，不以旧版本号或伪接口冒充漏洞。
- 跨语言 SSO 应在独立进程和不同 Origin 中使用成熟 OIDC Provider/Client 库；当前 SSO 0.1 只算单应用逻辑 SP 基线。
- 页面以简体中文为主，业务操作可正常使用。
- 真实漏洞逻辑优先；如果原漏洞依赖特定框架机制，必须说明这是报告驱动的教学改编，不能宣称为原始代码复现。
- 保持每个阶段可独立放 Flag；多个漏洞可以在同一个业务模块中形成连续路径。
- 不在研究完成前创建额外 PR；先把同一批内容做完整，再统一验收和提交。


## 7. 新生迎新独立应用（2026-12-06）

迎新系统作为 CampusHub 数字校园的独立 Node.js + Express + SQLite 应用，不改写现有 PHP CampusHub。

**身份决策：**
- 新生预报到先使用独立 Pre-admission Identity（本科考生号 / 研究生学号）。
- 手机验证、录取身份确认和账号激活完成后，再与正式 Campus IDP 身份建立显式关联。
- 当前 Campus SSO 0.1 是 PHP 单应用逻辑 SP，不是标准 OIDC Provider；Node.js 不复制 PHP Session 或自制跨语言票据。跨 Origin 接入必须等 Campus IDP 提供标准 OIDC。

**第一版实现范围（0.1.0 CI 已通过）：**
- 公开迎新首页、指南和 FAQ；
- 新生登录、短信验证、账号激活；
- 资料确认、抵校行程、宿舍信息、缴费状态和绿色通道；
- 招生办、辅导员、财务、现场核验和系统管理员工作台；
- 独立 Session、SQLite 持久化、操作审计和隔离 SMS 测试收件箱。

**认证研究：**
- 可预测默认凭据已作为第一道独立 Challenge 实现；
- 手机验证状态未绑定目标身份已作为第二道 Challenge 实现，参考 SMS Alert CVE-2026-15014 的身份绑定根因；
- OTP 跨用途复用、重放、手机号变更未验证旧因子和短信发送滥用仍是后续候选。
- 安全基线 OTP 保持随机、短时、单次消费、错误次数限制，并绑定账号、手机号、用途与 Session。第二题的故意缺陷仅位于手机号变更最终处理器对 verified_account_id 与目标账号的比较；不得让激活流程或其他普通业务无意中出现身份混淆。

实现说明见 [迎新应用 README](../campus-orientation/README.md)、[身份与安全设计](../campus-orientation/SECURITY_DESIGN.md) 和 [迎新业务研究](ORIENTATION_SYSTEM_RESEARCH.md)。0.1.0 基础 CI #47632296626 已通过。0.2.0 首道可预测默认凭据 Challenge 已通过完整验收（#47634209206）。0.3.0 第二道手机号验证身份绑定 Challenge 的路由、Flag 与静态约束已通过 CI #47640460083；CI #47685908776 已通过 OTP / 短信 Session 隔离单元测试、桌面 Chromium 和重启持久化；完整跨账号玩家链 E2E 仍未自动化验收。人工复核和 OIDC 尚未交付。
