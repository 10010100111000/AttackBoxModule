# CampusHub — 高校综合服务平台

**状态：** 0.2.0 十个业务场景已通过 CI；开发分支的 Campus SSO 0.1 已实现并通过 CI，尚未合并发布。人工页面与安全复核仍待完成。  
**当前实现：** PHP 8.3 单体 Web 应用；**长期规划：** PHP / Python / Node.js 多应用数字校园。  
**玩家语言：** 简体中文。  
**目标：** 用一个可正常操作的高校门户，承载账户、选课、成绩、校园卡、报修和教师管理等不同业务逻辑案例。

**长期设计基准：** [数字校园业务规划](DIGITAL_CAMPUS_PLAN.md)、[多技术栈与开源项目引用策略](IMPLEMENTATION_POLICY.md)、[业务逻辑漏洞完整覆盖矩阵](BUSINESS_LOGIC_COVERAGE.md)。

**迎新专项研究：** [中国高校迎新系统业务研究](ORIENTATION_SYSTEM_RESEARCH.md)。已对照多所高校 2025/2026 级官方指南，确认账号标识、初始密码、激活流程和网上预报到业务存在差异。

**当前扩展研究：** [校园商城与交易系统第一轮研究](COMMERCE_RESEARCH.md)。该文档记录真实漏洞来源、上游修复差异、业务流程设计、SQLite 并发约束和首批 E2E 计划；其中候选均未计入已实现 Challenge。


**独立迎新应用（0.3.0 两道认证 Challenge）：** [Campus Orientation](../campus-orientation/README.md) 使用 Node.js + Express + SQLite，负责 Pre-admission Identity、手机验证和网上预报到。第一道可预测默认凭据 Challenge 已通过完整 HTTP CI；CI #47696780067 通过 OTP 账号/Session 绑定静态约束、短信收件箱会话隔离、工作人员角色边界、辅导员学院名单隔离、财务/现场报到名单拒绝，以及桌面和扩展的 390px 学生/工作人员页面验收。第二题完整玩家路径仍待独立 E2E，不能将权限和页面测试等同于第二题通过。后续在 Campus IDP 提供标准 OIDC 后接入为独立 SP。

**身份架构与实现：** [CampusHub SSO 设计与漏洞研究](SSO_DESIGN.md)。`lab/campus-hub-sso` 已实现 Campus IDP、五个逻辑 SP、独立会话和授权码流程；[SSO 漏洞专项研究](SSO_VULNERABILITY_RESEARCH.md) 已核对真实漏洞来源，故意漏洞 Challenge 尚未加入。当前 SSO 0.1 仍是同一 PHP 应用内的逻辑 SP，跨语言/独立 Origin SSO 是后续阶段。

## 1. 设计范围

CampusHub 不是高校真实厂商产品的源码复现，也不是完整教务系统。它是一个轻量级教学应用，采用原生 PHP、服务端渲染 HTML、PDO SQLite 和少量 CSS，不使用前后端分离、Laravel、Vue、React、Redis、消息队列或外部支付服务。

0.2.0 历史版本使用共享 PHP Session；当前开发分支已改为 Campus IDP + 多个逻辑 SP。用户只在 IDP 输入一次账号密码，各 SP 使用独立 Cookie 和服务端会话。当前业务角色：
- 学生：个人资料、选课、考试安排、成绩查询、校园卡、宿舍报修。
- 教师：课程分组、考试特殊安排、成绩复核和课程成员管理。
- 维修人员：查看维修工单、分配处理人、更新工单状态。
- 信息化服务台：账号状态与课程成员查询。
- 管理员：用户、角色和系统审计记录。

当前 CampusHub 0.2.0 业务模块位于同一个 PHP 应用。长期数字校园允许独立的 PHP、Python、Node.js 应用；只有当不同运行时、SSO 或基础设施边界具有教学价值时才拆成独立部署单元。

## 2. 技术与部署

- PHP 8.3 CLI 内置 Web Server。
- HTML + 少量 CSS，服务端渲染。
- PDO SQLite；数据库路径 /var/lib/campus-hub/campus.sqlite。
- 一个 Docker 镜像、一个容器、一个 HTTP 端口（8000）。
- 不使用 Docker Compose，不依赖外部数据库、Redis、支付网关或邮件服务。
- SSO 回调基址通过 `CAMPUS_SSO_PUBLIC_ORIGIN` 配置；必须与玩家实际访问的外部协议、主机名和端口一致。
- database/seed.php 在容器启动时初始化数据库和演示数据。
- flags/releases/0.2.0.json 是不可变 Flag 清单；Flag 写入正常业务记录，不提供专用 Flag API。

## 3. 玩家入口

部署后将 campus-hub.ttp.test 解析到靶机 IP，访问：

- http://campus-hub.ttp.test:8000/

本地 Docker 部署：

~~~sh
docker build -t ttp-campus-hub:0.2.0 -f labs/campus-hub/Dockerfile labs/campus-hub
docker run -d --name campus-hub -e CAMPUS_SSO_PUBLIC_ORIGIN=http://campus-hub.ttp.test:8000 -p 127.0.0.1:8000:8000 -v campus-hub-data:/var/lib/campus-hub ttp-campus-hub:0.2.0
~~~

请只将端口接入隔离的 Lab 网络，不要把故意包含业务逻辑缺陷的训练应用暴露到公网。

## 4. 演示账号

| 身份 | 账号 | 密码 |
|---|---|---|
| 学生 | zhangwei / 学号 20230001 | student2026 |
| 学生 | lisi / 学号 20230002 | student2026 |
| 教师 | teacher_wang | teacher2026 |
| 教师 | teacher_chen | teacher2026 |
| 后勤维修 | repair_liu | repair2026 |
| 信息化服务台 | support_zhou | support2026 |
| 系统管理员 | campus_admin | admin2026 |

演示账号用于正常业务探索。新生注册和账号激活也可以从统一身份认证页面开始。

## 5. 第一批 Challenge

所有场景均使用真实的业务状态和数据库记录。下表的公开漏洞是设计依据；CampusHub 是报告驱动的教学重建，不是 Open edX、Moodle、Paymenter 或 AVideo 的原始源码复现。

| Challenge | 业务入口 | 真实逻辑来源 | 当前重建方式 |
|---|---|---|---|
| 统一身份认证 | 新生注册 / 账号激活 | [Open edX GHSA-m6rg-rp98-4crw / CVE-2026-34736](https://github.com/openedx/edx-platform/security/advisories/GHSA-m6rg-rp98-4crw) | 注册响应泄露激活密钥，并允许未激活账号获得登录会话，组合绕过邮箱激活 |
| 邮箱认证状态 | 个人资料 / 修改邮箱 | [Paymenter GHSA-rv89-wch8-c574](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-rv89-wch8-c574) | 修改邮箱后未重置已验证状态 |
| 跨课程分组 | 教师工作台 / 分组管理 | [Moodle MSA-26-0038](https://moodle.org/security/index.php?o=3&p=2) | 验证教师管理课程，但未验证教学分组属于该课程 |
| 考试安排 | 教师工作台 / 特殊安排 | [Moodle MSA-26-0061](https://moodle.org/security/) | 验证教师管理课程，但未验证测验属于该课程 |
| 成绩重新计算 | 成绩查询 / 复核申请 | [Moodle MSA-26-0037](https://moodle.org/security/index.php?o=3&p=2) | 重新计算成绩的服务端操作缺少能力检查 |
| 饭卡充值回调 | 校园卡 / 支付流水 | [AVideo GHSA-95jh-7r58-xmxw / CVE-2026-33731](https://github.com/WWBN/AVideo/security/advisories/GHSA-95jh-7r58-xmxw) | 签名校验逻辑、回调字段可信度和支付批准状态检查存在组合缺陷 |
| 饭卡余额结算 | 校园卡 / 食堂消费 | [Paymenter GHSA-66gw-p8pv-fm9v](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-66gw-p8pv-fm9v) | 多笔支付复用同一余额快照，未在结算时重新验证当前余额 |
| 宿舍报修 | 学生报修 / 工单详情 | [Paymenter GHSA-x93q-x9pc-w5hw](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-x93q-x9pc-w5hw) | 报修单接受其他用户的设备编号；教学版的回执还展示关联设备档案 |
| 助教权限 | 教师工作台 / 成员角色 | [Paymenter GHSA-3f8w-r9h8-xmh4](https://github.com/Paymenter/Paymenter/security/advisories/GHSA-3f8w-r9h8-xmh4) | 课程级成员角色操作未限制可分配的全局角色 |
| 信息化服务台权限 | 账号与课程成员查询 | [Open edX GHSA-95xv-3c54-c3pw / CVE-2026-97702](https://github.com/openedx/openedx-platform/security/advisories/GHSA-95xv-3c54-c3pw) | 缺少全局服务台权限门禁，普通登录用户可枚举账号；教师可查看自己课程范围内的目标用户角色 |

### 来源说明

- Open edX、Moodle、Paymenter 和 AVideo 的条目来自各项目公开安全公告。
- Moodle MSA 条目是 Moodle 官方安全公告；其他 GHSA 条目是对应项目维护者发布的 GitHub Security Advisory。不同来源的审核状态和严重性并不相同。
- 宿舍报修场景是对 Paymenter 服务引用越权问题的教学改编：原公告描述的是工单关联到其他用户服务后，支持人员可能处理无关服务；CampusHub 为了让学习结果可观察，在工单回执中展示了关联设备档案。不要将其描述为 Paymenter 原始影响的逐字复现。
- 饭卡余额场景将 Paymenter 的余额更新竞态转化为可重复的双阶段支付授权流程，便于在 SQLite 环境稳定演示；它是报告驱动的确定性重建，不是原项目的并发时序复刻。

## 6. 业务数据

- 课程：Web 安全基础、数据结构与算法、数据库系统原理。
- 角色：学生、教师、维修人员、信息化服务台工作人员、管理员。
- 0.2.0 版本共包含 10 个独立 Flag；0.1.0 的九个 Flag 保持不变。
- 校园卡：余额、充值订单、支付流水、消费记录。
- 维修：设备档案、报修单、工单状态和维护记录。
- 考试：测验、考试时间、个人特殊安排。
- 成绩：原始成绩、惩罚系数、最终成绩和重新计算记录。

## 7. 验收范围

CI 需要验证：
1. PHP 文件语法、Flag Manifest 和 Challenge 答案一致。
2. Docker 镜像构建、容器健康检查和首页路由。
3. 学生、教师、维修人员、信息化服务台和管理员正常登录及普通业务页面。
4. 十个业务逻辑场景分别通过玩家侧 HTTP 流程触发。
5. 负面控制：不相关用户不能读取其他账号的普通资料；正常支付和选课流程仍可工作。
6. SQLite 数据在容器重启后持久化。

0.2.0 的 Docker / HTTP E2E 与重启持久化验收已通过。人工页面与安全复核尚未完成；在人工复核前不创建发布 PR，也不合并到主分支。

## 8. 最近一次 CI 验收（0.2.0）

- GitHub Actions：通过（2026-12-05，Run #47560439314）。
- PHP 语法、不可变 Flag Manifest 与 10 个 Challenge 答案一致性：通过。
- 十个业务逻辑场景的独立玩家侧 HTTP E2E：通过。
- 学生、教师、维修人员、信息化服务台和管理员登录与普通页面导航 smoke：通过。
- 正常选课、正常支付、报修人员处理工单及跨用户工单隔离负向测试：通过。
- 容器重启后课程分组、考试安排、成绩、钱包、全局角色审计、维修工单和课程角色记录持久化：通过。
- 镜像大小：116,536,296 bytes（约 111.3 MiB）。
- 运行时内存：约 14.74 MiB / 384 MiB，进程数 1。
- 人工页面与安全复核：待完成。
- 额外修复：成绩处理日志按管理员、授课教师和提交操作的学生分别限制可见范围；支付回调按交易流水执行幂等，避免通过更换事件标签重复入账。

CI 证据：https://github.com/10010100111000/AttackBoxModule/actions/runs/47549485825

## 9. Campus SSO 0.1（开发分支已实现）

- Campus IDP：统一身份认证和中心登录会话。
- Academic SP：选课、考试、成绩和教师工作台。
- Finance SP：校园卡、商城、订单和支付记录。
- Housing SP：宿舍设备、报修和维修工单。
- Support/Admin SP：服务台与系统管理。
- 每个逻辑 SP 有独立 Cookie 和本地会话；IDP 通过短时授权码实现同一 PHP 应用内的免重复登录。
- CI #47573982688 已验证跨 SP 会话隔离、授权码重放拒绝、SP 本地登出、IDP 全局登出及原有业务场景。
- SSO 0.1 的安全基线已实现；Login CSRF、并发授权码重复兑换、跨 SP 票据混用和不完整全局登出等故意漏洞 Challenge 尚未实现。
- 跨 PHP/Python/Node.js 独立应用的 SSO 尚未完成；后续应采用成熟 OIDC Provider/Client 库并做真实跨 Origin 验收。
