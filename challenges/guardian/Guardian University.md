---
category: Linux Privilege Escalation
tags:
  - IDOR
  - Stored XSS
  - CSRF
  - PHP Filter Chain
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: 学生、教职工、管理与运维流程共享同一套门户和身份数据；请沿着真实业务对象与账户边界调查。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。教职工审阅、学校管理和内部维护流程也依赖同一套环境中的账户与服务。

请从普通学生入口开始，检查门户实际授予的访问范围，并继续验证教职工、管理和系统维护账户之间的权限边界。每个 Quiz 对应一个真实业务记录或身份边界。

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
title: Lecturer Workspace
kind: flag
prompt: |
  提交讲师工作区中显示的完整 Flag。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: Administration Report
kind: flag
prompt: |
  提交学校管理报告中显示的完整 Flag。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: Web Service Identity
kind: flag
prompt: |
  提交通过 Web 服务身份访问到的完整 Flag。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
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

~~~quiz
title: Root Account
kind: flag
prompt: |
  提交目标系统最高权限账户所持有的完整 Flag。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
