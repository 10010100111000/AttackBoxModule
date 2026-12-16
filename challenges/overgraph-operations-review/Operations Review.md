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

OverGraph 的运维团队在管理控制台中保存了私有 Operations Review 记录。请从公开公司网站开始，独立调查员工工作流、消息处理与管理员访问边界，确认能否取得该记录。

**初始访问入口：** `http://graph.trytopwn.test/`。该公开站点按 Host 选择应用，因此先将 `graph.trytopwn.test` 映射到靶机 IP。

从公开首页进入员工门户。门户主机名可从页面链接中发现；随后查看门户加载的前端脚本，确认后续服务地址。只在发现后再配置相应名称，不要预先添加尚未发现的主机名。本题不依赖 Account Registration Challenge 的完成记录或已有会话，需要从公开入口重新完成账户注册及后续调查。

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
  先检查普通账户能够查询哪些员工任务及其归属字段，再观察消息功能是否会让管理员浏览用户提交的链接。继续分析公开站点的重定向行为、管理员浏览器的脚本执行上下文，以及管理员凭据在前端如何保存和使用。
~~~
