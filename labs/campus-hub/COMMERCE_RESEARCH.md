# CampusHub 第一轮研究：校园商城与交易系统

**研究版本：** 1.0  
**日期：** 2026-12-06  
**目标基线：** CampusHub 0.2.0  
**建议后续版本：** 0.3.x 起分批实现  
**状态：** 来源与业务设计研究完成；Campus SSO 0.1 已实现并通过 CI。商城业务切片仍待实现，排在 SSO 0.2 漏洞场景研究之后。

## 1. 研究结论

第一轮不应只做一个“商品列表 + 购物车”。应建立一条真实、可操作、跨模块关联的校园交易链：

`商品目录 → 商品配置/套餐 → 购物车 → 优惠资格 → 优惠券 → 库存预留 → 订单 → 支付确认 → 履约/服务开通 → 退款/撤销`

这一业务链可以自然承载多种不同根因的业务逻辑缺陷：

1. 客户端控制价格、总价或数量；
2. 优惠资格与购物车最终状态不一致；
3. 首期优惠被错误带入续费；
4. 单次优惠券使用次数被并发绕过；
5. 库存检查与库存扣减之间存在竞态；
6. 客户端注入未声明的商品配置/服务参数；
7. 财务后台权限、账单归属和 API 关系授权错误。

这些不是七个改名后的 IDOR。它们分别破坏价格可信度、优惠资格、订阅定价、限额不变量、库存不变量、服务配置边界和财务授权边界。

**建议第一批实现 5 个核心场景，另外把价格/数量、购物车优惠资格作为商城基础场景一起建设。** 退款、财务后台和支付网关授权放在后续批次，避免和现有校园卡回调/余额竞态重复。

## 2. 真实来源研究

### 2.1 Paymenter：结账配置参数注入 — CVE-2026-47198

- Advisory：GHSA-5q4q-834j-g8g4
- 修复版本：Paymenter 1.5.1
- 受影响机制：Livewire Checkout 的 `checkoutConfig` 可通过 URL query 参数写入；校验规则只针对扩展声明的配置键生成，但购物车保存时将传入的所有键值写入 Service properties；后续服务开通逻辑把这些属性传给扩展。
- 上游修复：在写入购物车前重新构建配置对象，只保留服务器端扩展定义的键和值。
- 原始代码位置：`app/Livewire/Products/Checkout.php`、`app/Livewire/Cart.php`、`app/Helpers/ExtensionHelper.php`。

**CampusHub 改编：校园云盘 / 宿舍网络套餐。**

学生购买一个有明确规格的校园服务套餐，例如 100 GB 云盘或 100 Mbps 宿舍网络。页面允许用户选择服务器定义的选项（套餐、时长、设备数等），但客户端不能注入 `quota_override`、`speed_limit_override`、`billing_period_override` 等未声明属性。

真实业务副作用应是订单完成后写入 `service_entitlements` / `service_subscriptions` 记录，玩家最终看到实际授予的额度或服务规格，而不是一个只返回 Flag 的测试接口。

**教学价值：** 参数白名单、服务端配置可信边界、Mass Assignment / 用户控制键值、订单配置与实际履约之间的一致性。

### 2.2 Paymenter：首期优惠永久影响续费 — GHSA-3w38-hv8f-f6m3

- 上游发布：Paymenter 1.5.9 的安全修复列表包含该公告。
- 代码证据：比较 `v1.5.8` 与 `v1.5.9` 的 `app/Livewire/Cart.php`，服务创建时判断优惠券属性的对象从组件状态 `$this->coupon` 改为数据库购物车状态 `$cart->coupon`。
- 业务含义：订阅/服务的 recurring price 应依据购物车中实际持久化的优惠券规则计算，而不是依赖可能为空或过期的 Livewire 组件属性。否则本应只对首期生效的优惠，可能被错误写入长期服务价格。

**CampusHub 改编：迎新优惠 / 校园云盘或宿舍网络订阅。**

- 迎新优惠仅减免第一期费用；
- 正常下单时，首期发票显示优惠后金额；
- 服务订阅必须保留正确的后续周期价格；
- 续费任务按服务记录和优惠规则计算下一期费用；
- 不允许前端组件状态决定后续账单价格。

**教学价值：** UI 状态与持久化业务状态分离、一次性优惠与 recurring price 的语义、订单创建和后续续费之间的状态一致性。

### 2.3 Sylius：单次促销/优惠券使用次数并发绕过 — CVE-2026-31824

- Advisory：GHSA-7mp4-25j8-hp5q
- GitHub Reviewed；CWE-362 / CWE-367
- 影响：Promotion 全局使用次数、Coupon 全局使用次数、每客户使用次数三类限制。
- 根因：资格检查读取内存中的旧计数；真正的使用次数更新发生在订单完成阶段；中间没有数据库锁或原子操作。多个并发请求都读到同一个旧计数，因此全部通过。
- 上游修复建议：在数据库中执行带使用上限条件的原子更新，只有实际更新到一行才允许完成；并在必要时对每客户使用记录加锁/约束。

**CampusHub 改编：限量校园餐券 / 教材优惠券。**

- 创建一张全局只能使用一次，或每名学生只能使用一次的优惠券；
- 玩家创建多个独立购物车/待完成订单；
- 多个 checkout completion 请求同时提交；
- 漏洞版本可能让多个订单都获得折扣并完成；
- 修复版必须确保只有允许数量的订单成功消费优惠券，其余订单应收到明确的业务失败结果。

**与 0.2.0 现有双重消费的区别：** 现有饭卡场景使用旧余额快照导致余额被多次扣减；本场景竞争的是优惠券/促销的使用次数，而不是钱包余额。它新增的是 Action Limit Overrun 和促销资格检查/消费之间的 TOCTOU。

**并发验收要求：** 必须由多个独立 HTTP 客户端同时完成订单，检查订单状态、优惠券计数、优惠券兑换记录和最终金额；不能用串行调用冒充并发。

### 2.4 Vendure：库存超卖 — GHSA-8ghm-q833-cmgp

- Vendure 3.7.4 修复。
- 根因：库存数量通过未锁定的 read-modify-write 更新；可售库存检查和实际分配分离；并发结账可能卖出超过库存的商品，导致 `stockAllocated` 与 `stockOnHand` 漂移。
- 修复：检查和分配时锁定库存行，限制分配数量不超过实际可售库存；无法满足的订单发出 StockShortfallEvent。
- 特别注意：Vendure 官方明确说明 SQLite / SQL.js 不支持 row-level locks，因此其锁机制在这些数据库上会退化为无锁读取并记录警告。

**CampusHub 改编：限量教材 / 校园周边 / 迎新礼包。**

- 库存只剩一件；
- 两个学生同时结账；
- 漏洞版本可能创建两笔都成功的订单，但实际只有一件库存；
- 修复版应在数据库层原子地执行条件扣减，例如仅当 `stock >= requested_quantity` 时扣减，并检查受影响行数；
- 订单状态、库存预留和支付状态必须一致，不能付款成功后才发现库存不足而没有补偿流程。

**CampusHub 技术约束：** 当前使用 PDO SQLite，不能照搬 PostgreSQL/MySQL 的 `SELECT ... FOR UPDATE`。应优先采用 SQLite 支持的条件原子 UPDATE、唯一约束和事务。并发 CI 必须启动多个 PHP HTTP worker；单 worker 的 PHP 内置服务器会把请求串行化，不能证明竞态。

### 2.5 PortSwigger：购物车优惠资格与最终状态不一致

PortSwigger 的业务逻辑案例展示了经典问题：购物车先加入符合门槛的商品以触发折扣，应用优惠后再移除符合门槛的商品，但最终结账仍保留折扣。

**CampusHub 改编：校园教材组合优惠 / 新生购物礼包。**

例如，购物车满三件教材才可享受组合优惠。服务端必须在每次购物车变更和最终 checkout 时，根据最终订单明细重新计算资格；不能只在用户点击“应用优惠”时计算一次。

**教学价值：** 业务规则依赖当前对象集合、优惠状态与购物车状态的耦合、步骤顺序和状态重算。

### 2.6 OWASP：价格与数量必须服务端重新计算

OWASP Business Logic Security Cheat Sheet 明确建议：客户端只提交商品标识和数量；服务端从可信商品记录重新计算价格、行金额、折扣、税费和总价。不要信任客户端提交的 `price`、`subtotal`、`discount` 或 `total`。

OWASP WSTG Payment Functionality 也明确列出数量篡改测试，包括负数、小数、重复移除和超出包装单位的数量。

**CampusHub 改编：商品价格/数量篡改。**

- 购物车只接受 product/variant ID、quantity 和允许的 option IDs；
- 单价、折扣金额、税额和总价全部服务端计算；
- quantity 必须是正整数，并符合单次购买上限、用户购买上限和库存；
- 测试负数、零、小数、极大整数、重复提交和数量更新；
- 不把整数溢出单独算作价格篡改；若实现了整数边界问题，应作为独立技术根因记录。

## 3. 第一轮场景优先级

| 优先级 | Challenge 候选 | 来源 | 根因 | 建议状态 |
|---|---|---|---|---|
| P1 | 购物车价格与数量篡改 | OWASP WSTG / PortSwigger | 客户端控制价格、总价或非法数量 | 首批基础场景 |
| P1 | 优惠资格在购物车变更后未重算 | PortSwigger Business Logic Examples | 优惠条件与最终订单状态脱节 | 首批 |
| P1 | 首期优惠错误地延续到续费 | Paymenter GHSA-3w38-hv8f-f6m3；v1.5.8→v1.5.9 源码修复 | 使用错误/过期组件状态决定持久化 recurring price | 首批 |
| P1 | 单次优惠券使用次数并发绕过 | Sylius CVE-2026-31824 / GHSA-7mp4-25j8-hp5q | TOCTOU；检查与计数更新不原子 | 首批并发场景 |
| P1 | 限量商品库存超卖 | Vendure GHSA-8ghm-q833-cmgp | 库存检查与分配分离；read-modify-write 丢失更新 | 首批并发场景 |
| P1 | 套餐 checkout 配置参数注入 | Paymenter CVE-2026-47198 / GHSA-5q4q-834j-g8g4 | URL 可写键未完整白名单；未声明参数被保存并影响服务开通 | 首批数字服务场景 |
| P2 | 受限财务人员修改学生余额 | Paymenter GHSA-jcmx-8h5f-9qwh；v1.5.9 权限修复 | 后台字段/模型操作缺少独立能力检查 | 后续财务后台 |
| P2 | 账单/服务所有权与管理面板上下文混淆 | Paymenter GHSA-h4x8-v7vh-37h6；v1.5.9 Policy 修复 | 普通用户所有权判断错误地覆盖管理面板权限判断 | 后续财务后台 |
| P2 | Admin API relationship include 权限绕过 | Paymenter GHSA-5c5c-cjjj-m6mr；v1.5.9 API 修复 | 未配置专属权限的关系字段默认被允许 include | 后续 API 场景 |
| P2 | 未授权支付捕获 / 订单与发票绑定缺失 | Paymenter GHSA-p5qc-4qfj-2rq7；v1.5.9 PayPal 路由修复 | 缺少认证、发票所有权、外部订单绑定、状态和币种检查 | 后续支付集成 |
| 暂缓 | 服务降级重复退款 | Paymenter CVE-2026-71537 / GHSA-5gmm-hjfj-8ff7 | 并发请求重复创建降级记录并增加余额 | 与现有钱包双重消费及新优惠券竞态有重叠，先不做 |

**注意：** Paymenter 2026-10-30 的多项公告由维护者发布，部分公告在独立跟踪资料中尚未显示为 GitHub Reviewed / OSV 收录。它们可作为真实代码研究线索，但必须同时保留原始版本差异和修复提交证据；不能只凭公告标题宣称复现。Paymenter v1.5.9 的发布记录和 v1.5.8→v1.5.9 源码差异提供了可复核的修复证据。

## 4. 推荐的校园业务结构

第一轮只需新增商城/交易所需的最小业务对象，不要一次性做成大型电商平台。

| 实体 | 作用 | 关键业务约束 |
|---|---|---|
| Product | 商品目录 | 上下架、所属分类、可购买身份 |
| ProductVariant | 具体规格/SKU | 价格、库存、可售状态 |
| ProductOption | 商品选项 | 只能选择服务端声明的选项 |
| Cart / CartItem | 用户购物车 | 商品、规格、数量、配置必须重新校验 |
| Coupon / Promotion | 优惠规则 | 时间、范围、门槛、次数、每人限制 |
| CouponRedemption | 优惠券兑换记录 | 唯一性、用户范围、订单关联 |
| Inventory | 库存 | 可售量、预留量、已售量不可漂移 |
| Order / OrderItem | 订单及明细 | 下单时保存可信价格快照 |
| Payment | 付款记录 | 金额、币种、订单和状态绑定 |
| Refund | 退款记录 | 累计退款不能超过实际支付金额；同一退款操作幂等 |
| ServiceSubscription | 校园数字服务订阅 | 当前套餐、首期价格、续费价格、状态 |
| ServiceEntitlement | 实际授予的服务额度 | 只能来自可信套餐与已完成订单 |

建议商品分两类：

1. **实体商品：** 教材、文具、校园周边、迎新礼包。支撑价格、数量、优惠券、库存和退款。
2. **数字服务/订阅：** 校园云盘、打印额度、宿舍网络套餐。支撑套餐配置、首期优惠、续费价格和服务额度。

这样既能覆盖传统电商，也能自然容纳 Paymenter 这类服务套餐/开通流程的真实业务逻辑。

## 5. 正常业务流程必须先实现

### 5.1 实体商品

1. 学生浏览商品和 SKU；
2. 查看真实价格、库存和购买限制；
3. 加入购物车、修改数量、移除商品；
4. 输入优惠券；
5. 复核订单明细、优惠、总价；
6. 创建订单；
7. 付款确认；
8. 库存从预留变为已售；
9. 查看订单和交易记录；
10. 对符合条件的订单发起退款。

### 5.2 数字服务/订阅

1. 学生选择服务套餐；
2. 选择服务器定义的套餐选项；
3. 应用首期优惠；
4. 创建服务订单；
5. 付款成功后创建订阅和服务额度；
6. 到期生成下一期账单；
7. 续费、升级、降级或取消；
8. 对符合条件的服务执行退款/余额返还。

## 6. 核心业务不变量

这些规则应同时写进服务端实现和 E2E 断言：

1. **Price Integrity：** 单价只能来自当前有效的 ProductVariant / Price 记录。
2. **Quantity Integrity：** quantity 是正整数，且受库存、单次上限和用户购买上限约束。
3. **Discount Eligibility：** 折扣始终基于最终购物车/订单明细重新计算。
4. **Coupon Usage Limit：** 全局和每客户使用次数必须在数据库层原子地消费；不能仅在应用层先 SELECT 再 UPDATE。
5. **Coupon Lifecycle：** 首期优惠、续费优惠和一次性优惠必须有明确、不同的语义。
6. **Inventory Conservation：** 已售和预留数量不能超过可售库存；失败/取消/超时必须释放预留。
7. **Configuration Allowlist：** 客户端只能提交服务器声明的选项和值；未声明的键不能写入服务额度或履约配置。
8. **Order Snapshot：** 订单明细保存结账时的可信价格、数量、优惠和币种快照；后续商品改价不能偷偷改变旧订单。
9. **Payment Binding：** 支付记录必须绑定具体订单、金额、币种和交易引用。
10. **Refund Conservation：** 累计退款不能超过原支付金额；退款只能关联原订单和原支付。
11. **Idempotency：** 同一支付、退款、优惠券兑换或库存提交不能因重试而产生多次副作用。
12. **Auditability：** 钱包、库存、优惠券和订单状态变更必须留下可核对的业务流水。

## 7. SQLite / 并发实现注意事项

CampusHub 当前是 PHP 8.3 + PDO SQLite。不能假设 SQLite 支持 PostgreSQL/MySQL 的行级 `SELECT ... FOR UPDATE`。Vendure 3.7.4 的文档和实现也明确说明 SQLite/SQL.js 不支持 row locks。

CampusHub 的并发保护优先采用数据库原子条件更新：

- 库存：`UPDATE inventory SET available = available - :qty WHERE variant_id = :id AND available >= :qty`，检查受影响行数。
- 优惠券：在单条条件更新中增加使用次数，并将 `used_count < max_uses` 作为 WHERE 条件；每客户限制另用唯一约束/原子记录维护。
- 订单状态：使用 `UPDATE orders SET status = :next WHERE id = :id AND status = :expected`，只有一个请求能成功迁移。
- 退款：使用原支付剩余可退款金额作为条件，且退款记录与余额/账本变更处于同一事务。

**并发 CI 约束：**

- 不要用单 worker 的 PHP 内置服务器测试竞态；单 worker 会把 HTTP 请求串行化。
- CI 需要用多个 PHP HTTP worker 或多个独立 PHP 进程。
- Python E2E 使用多个独立会话，并用 barrier 同步发起请求。
- 每个测试使用独立数据库卷或确定性重置数据。
- 检查最终数据库状态，而不只检查 HTTP 200。
- 如果 SQLite 运行环境只能验证原子 SQL 约束而无法稳定重现某个竞态，就把它标记为“并发安全回归测试”，不要虚称已经复现真实 race。

## 8. 第一轮 E2E 验收矩阵

| 场景 | 正常路径 | 漏洞路径 | 修复/负向断言 |
|---|---|---|---|
| 价格篡改 | 正常商品价格结账 | 修改客户端 price/total | 订单金额仍由服务端价格计算 |
| 数量边界 | 购买允许数量 | 负数、零、小数、极大数量 | 拒绝非法数量；库存不变 |
| 优惠门槛 | 满足门槛后享优惠 | 达标后移除资格商品再结账 | 最终订单不再满足条件则移除优惠 |
| 首期优惠 | 首期账单使用优惠 | 续费沿用首期优惠 | 首期折扣、续费原价分别正确 |
| 单次优惠券竞态 | 正常兑换一次 | 多个并发订单兑换同一限量券 | 最终成功兑换数量不超过上限 |
| 库存超卖 | 正常购买库存商品 | 多个请求争抢最后一件 | 成功订单/预留数量不超过库存 |
| 套餐配置注入 | 使用声明的选项购买服务 | 注入未声明配置键或超限值 | 未声明键不落库；最终额度不超套餐 |
| 正常退款 | 对已支付订单部分退款 | 超额、重复、跨订单退款 | 累计退款不超过已支付金额；重试幂等 |
| 财务后台（后续） | 授权财务人员按范围调整 | 无 credits.update 权限的受限人员修改余额 | 返回拒绝；账本和余额不变 |

## 9. 本轮决策

**第一轮实现顺序建议（已按身份基础依赖调整）：**

0. [Campus SSO 0.1](SSO_DESIGN.md) 正常 IDP / 多 SP 登录、独立会话和全局登出已经通过 CI；商城后续应直接接入 Finance SP，不再使用旧共享 Session。


1. 先建立商品、SKU、购物车、订单、订单明细和基础库存的正常业务；
2. 实现价格/数量服务端重算与最终购物车优惠资格；
3. 实现首期优惠与续费价格；
4. 实现限量优惠券，并用真实并发 HTTP E2E 验证使用次数；
5. 实现库存预留/扣减，并用真实并发 HTTP E2E 验证不超卖；
6. 加入数字服务套餐配置白名单；
7. 完成以上内容后，再研究退款、财务权限、账单所有权和 API relationship include。

本轮先交付研究和设计，不直接把所有候选写进 PHP。每个场景进入开发前仍需单独建立来源卡、业务不变量、角色/对象、攻击路径和 Flag 阶段。

## 10. 参考来源

### 官方安全公告与修复证据
- [Paymenter GHSA-5q4q-834j-g8g4 / CVE-2026-47198](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-5q4q-834j-g8g4)
- [Paymenter GHSA-3w38-hv8f-f6m3](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-3w38-hv8f-f6m3)
- [Paymenter v1.5.8 → v1.5.9 source diff](https://github.com/Paymenter/Paymenter/compare/v1.5.8...v1.5.9)
- [Paymenter v1.5.9 release notes](https://github.com/Paymenter/Paymenter/releases/tag/v1.5.9)
- [Sylius GHSA-7mp4-25j8-hp5q / CVE-2026-31824](https://github.com/Sylius/Sylius/security/advisories/GHSA-7mp4-25j8-hp5q)
- [Craft Commerce GHSA-wjxr-5jcm-hjgj](https://github.com/craftcms/commerce/security/advisories/GHSA-wjxr-5jcm-hjgj)
- [Vendure GHSA-8ghm-q833-cmgp](https://github.com/vendurehq/vendure/security/advisories/GHSA-8ghm-q833-cmgp)
- [Vendure v3.7.4 changelog](https://github.com/vendurehq/vendure/releases/tag/v3.7.4)

### 权威测试与设计指南
- [OWASP Business Logic Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html)
- [OWASP WSTG — Testing Payment Functionality](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/10-Business_Logic_Testing/10-Test_Payment_Functionality)
- [PortSwigger — Business Logic Vulnerabilities](https://portswigger.net/web-security/logic-flaws)
- [PortSwigger — Business Logic Vulnerability Examples](https://portswigger.net/web-security/logic-flaws/examples)
- [PortSwigger — Smashing the State Machine](https://portswigger.net/research/smashing-the-state-machine)

---

**研究状态说明：** 本文列出的候选是研究结论，不是已实现 Challenge。只有实现正常业务、玩家侧利用 E2E、负向测试、数据状态断言和 Flag 一致性检查全部通过后，才能在覆盖矩阵中标记为“已实现”。
