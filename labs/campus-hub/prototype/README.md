# CampusHub 中文高校门户原型

本原型已从通用英文 SaaS Dashboard 风格调整为中国高校常见的学校官网、统一身份认证、网上办事大厅和师生信息门户结构。

## 参考学校

本轮选择 **华中科技大学（HUST）** 作为主要业务与信息架构参考，重点参考其公开的“智慧华中大 / 网上办事大厅”服务说明，而不是照搬校徽、校名、真实师生数据或受保护的品牌素材。

官方资料说明：网上办事大厅面向教工、学生和部门，支持教学、工作、生活类流程审批；师生通过统一身份认证登录，电脑端可从信息门户进入，移动端通过企业微信工作台访问；申请人可查看办理进度，审批人员在“待办”中处理事项。

参考资料：
- 华中科技大学网络与信息化办公室《办事大厅》：https://imo.hust.edu.cn/sjyyyfw/fwlb/bsdt.htm
- 华中科技大学官方页面说明的“智慧华中大”信息门户、网上办事大厅及审批流程。
- 西安工程大学教育数字化应用服务平台说明：https://nmc.xpu.edu.cn/info/1029/2256.htm （仅作为多系统集成、应用分类的补充参考，不作为主视觉参考）

## 页面

- `index.html`：中文学校官网门户，含学校概况、机构设置、人才培养、科学研究、新闻公告、信息服务；
- `login.html`：中文统一身份认证页，含账号密码、手机验证码、扫码登录入口；
- `student.html`：学生信息门户，含课表、成绩、选课、图书、财务、宿舍、校园卡和待办；
- `teacher.html`：教师信息门户，含教学班、考试、成绩、待办、已办；
- `admin.html`：网上办事大厅服务目录、分类和个人办事入口；
- `service-detail.html`：服务事项指南、对象、办理方式和流程；
- `application-form.html`：学生宿舍维修申请表单；
- `progress.html`：我的申请、办理状态和流程时间线；
- `approval-detail.html`：工作人员审批详情和办理意见；
- `staff-workbench.html`：部门待办、办理中和已办工作台；
- `academic.html`：本科教务，课表、成绩、选课、考试和学籍；
- `student-affairs.html`：学生工作，请假、奖助学金、宿舍和辅导员服务；
- `campus-card.html`：校园卡余额、充值、消费明细和卡片服务；
- `library.html`：馆藏检索、借阅、续借与预约；
- `oa.html`：教职工协同办公、公文流转、会议和待办。
- `assets/campus.css`：统一中文高校门户视觉样式。

## 业务规划与迁移审查

- `../BUSINESS_DOMAIN_AND_VULNERABILITY_PLAN.md`：全校业务域、数据归属、角色范围和漏洞教学矩阵；
- `../LEGACY_IMPLEMENTATION_AUDIT.md`：旧 PR #248 中 PHP / Node.js 实现的架构级审查与迁移建议；
- `../CHINESE_UNIVERSITY_REFERENCE.md`：中国高校参考资料与页面结构依据；
- `../DATABASE_RELATIONSHIP_DESIGN.md`：数据库关系与旧数据迁移映射；
- `../DEPLOYMENT_AND_SERVICE_BOUNDARIES.md`：第一期应用部署拓扑和信任边界。

## 预览

```sh
python3 -m http.server 8088 --directory labs/campus-hub/prototype
```

访问 `http://127.0.0.1:8088/`。静态原型页面之间可以导航，但未接入真实后端。学校门户、学生/教师信息门户、网上办事大厅、服务事项申请/审批，以及教务、学工、校园卡、图书馆和 OA 页面均为虚构业务展示。

## 办事流程预览

从 `admin.html` 的“学生宿舍维修申请”进入服务指南，点击“开始办理”进入申请表单；提交后进入 `progress.html`。工作人员可从 `staff-workbench.html` 打开待办并进入 `approval-detail.html`。页面流转仅用于静态演示，尚未持久化表单或执行真实审批。

## 原型边界

- TTP大学及所有人员、课程、审批和统计均为虚构数据。
- 本原型参考高校常见的信息门户与网上办事大厅模式，不冒充华中科技大学官方系统。
- 登录、审批和业务入口目前仅为 UI 展示，尚无实际身份认证和业务写入。
- SSO 后续必须由 Campus IDP 实现标准 OIDC，RP 负责本地授权。
- 页面采用固定版本 Bootstrap 5.3.3 和 Bootstrap Icons 1.11.3；正式部署前评估将依赖文件纳入镜像，以支持隔离网络离线运行。
