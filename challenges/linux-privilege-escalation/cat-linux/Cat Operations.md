---
summary: 从已取得的 Web 服务端访问继续调查员工账户、系统日志与内部项目审核流程。
level: medium
lab: cat
---

# Cat Operations

This assessment continues from the access recovered during the Cat Contest Web assessment. Review the host's staff accounts, ordinary operational records, and internal development workflow.

The internal source-control service and mail service are not exposed as public target ports. Use the access you have already established to investigate how those services are intended to be reached.

~~~quiz
title: Staff User Flag
kind: flag
prompt: |
  通过数据库凭据与系统日志调查，取得 Axel 的 SSH 访问权限并提交 User Flag。
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Internal Review Root Flag
kind: flag
prompt: |
  调查内部 Gitea 项目与管理员浏览器的审核流程，取得 root 权限并提交 Root Flag。
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
