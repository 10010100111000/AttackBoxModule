---
category: Web Security
tags:
  - IDOR
  - Open Redirect
  - XSS
  - CSRF
  - AngularJS CSTI
summary: 运维团队需要查看一条仅对管理员开放的 Operations Review 记录。
level: hard
lab: overgraph
---

# Operations Review

OverGraph 的运维团队在管理控制台中保存了私有 Operations Review 记录。调查员工工作流、消息处理与管理员访问边界，确认能否取得该记录。

**初始访问入口：** `http://graph.trytopwn.test/`。该站点按 Host 选择应用，请先将 `graph.trytopwn.test` 映射到靶机 IP。

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  独立完成账户注册，并提交新账户私有 Inbox 中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  从公开入口重新申请验证码，比较无效验证码与 JSON 对象形式的 code 参数在服务端的处理差异，再完成普通账户注册。
~~~

~~~quiz
title: Operations Review
kind: flag
prompt: |
  取得管理员控制台访问能力，找到私有 Operations Review 记录并提交其中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
hint: |
  检查普通账户能够查询的员工任务范围，以及消息功能如何处理用户提交的链接。再留意管理端打开外部内容时的浏览器安全边界。
~~~
