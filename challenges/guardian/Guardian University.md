---
category: Linux Privilege Escalation
tags:
  - Web
  - Linux
  - University
summary: Guardian University 校园门户与校内服务安全评估。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。教职工审阅、学校管理和内部维护流程也依赖同一套环境中的账户与服务。

请使用提供的普通账户探索校园门户及相关校内服务，并完成下列任务。

**访问方式：** HTTP/80 与 SSH/22。将以下主机名解析到靶机 IP：

- `guardian.trytopwn.test`
- `portal.guardian.trytopwn.test`
- `gitea.guardian.trytopwn.test`

~~~quiz
title: University Record 01
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: University Record 02
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: University Record 03
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: University Record 04
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
match: trim
~~~

~~~quiz
title: University Record 05
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: University Record 06
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~

~~~quiz
title: University Record 07
kind: flag
prompt: |
  提交本题对应的完整 Flag。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
