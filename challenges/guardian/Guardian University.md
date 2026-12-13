---
category: Linux Privilege Escalation
tags:
  - IDOR
  - XSS
  - CSRF
  - File Inclusion
  - Password Cracking
  - SSH
  - Sudo
summary: Guardian University 校园门户与校内服务安全评估。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。教职工审阅、学校管理和内部维护流程也依赖同一套环境中的账户与服务。

请使用提供的普通账户探索校园门户及相关校内服务，并完成下列任务。

~~~quiz
title: 校内通信记录
kind: flag
prompt: |
  请提交校园门户站内通信记录中的完整 Flag。
hint: 从普通学生账户能够看到的消息与会话资料入手，留意记录与账户之间的关系。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: 教学工作区
kind: flag
prompt: |
  请提交教学工作区内保存的完整 Flag。校内通信记录中的标记应填在通信记录一栏。
hint: 作业提交与批改是学生和教职工共同使用的业务流程，留意文件预览在不同角色之间的流转。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: 校务管理资料
kind: flag
prompt: |
  请提交学校管理业务资料中的完整 Flag。此项关心校务记录，与服务器管理权限无关。
hint: 注意学校管理人员在正常审核流程中会执行哪些操作，以及这些操作如何影响账户和公告。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: 校园门户的运行账户
kind: flag
prompt: |
  请提交负责运行校园门户的服务账户持有的完整 Flag。
hint: 应用访问能力建立后，继续检查服务进程的运行身份及其可访问的本地资源。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
match: trim
~~~

~~~quiz
title: 校园服务器的普通用户
kind: flag
prompt: |
  请提交校园服务器上普通用户个人账户持有的完整 Flag。该账户与门户服务账户分开计分。
hint: 区分应用账户和操作系统账户，检查内部服务是否复用了身份信息。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: 校内维护人员账户
kind: flag
prompt: |
  请提交校内维护账户持有的完整 Flag。系统管理员另有独立的提交项。
hint: 检查系统维护工具、脚本及其文件权限，关注不同用户对执行内容的影响。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~

~~~quiz
title: 校园服务器的系统管理员
kind: flag
prompt: |
  请提交负责管理校园服务器的系统管理员持有的完整 Root Flag。
hint: 最后审查高权限服务管理工具对配置与加载行为的校验边界。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
