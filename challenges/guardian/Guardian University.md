---
category: Linux Privilege Escalation
tags:
  - IDOR
  - Password Cracking
  - Credential Reuse
  - Sudo
summary: 课程门户、教职工通信与内部维护工具共享同一套身份数据；请检查不同角色之间的访问边界。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。学校的内部维护流程也依赖这套环境中的账户与工具。

请从普通学生入口开始，检查门户实际授予的访问范围，并继续验证内部账户与维护工具的权限边界。目标是取得下列业务记录与账户各自持有的完整 Flag。

**访问方式：** HTTP/80 与 SSH/22。将以下主机名解析到靶机 IP：

- `guardian.trytopwn.test`
- `portal.guardian.trytopwn.test`
- `gitea.guardian.trytopwn.test`

~~~quiz
title: Private Conversation
kind: flag
prompt: |
  提交受限会话记录中保存的完整 Flag。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: Jamil Account
kind: flag
prompt: |
  提交通过 SSH 访问的 Jamil 账户所持有的完整 Flag。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: Mark Maintenance Account
kind: flag
prompt: |
  提交维护工具执行身份 Mark 所持有的完整 Flag。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~
