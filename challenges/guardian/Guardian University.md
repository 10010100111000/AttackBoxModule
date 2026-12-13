---
category: Linux Privilege Escalation
tags:
  - IDOR
  - Stored XSS
  - CSRF
  - File Inclusion
  - Password Cracking
  - SSH
  - Sudo
summary: "一份作业交上去以后，学生、老师和教务人员看到的内容各有什么不同？"
level: hard
lab: guardian
---

# 校园门户

Guardian University 的学生在校园门户里交作业、查成绩，也可以给老师发私信。老师在这里批阅作业、发布通知。

请使用平台提供的普通账户。

访问入口为 `http://guardian.trytopwn.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`guardian.trytopwn.test`、`portal.guardian.trytopwn.test`、`gitea.guardian.trytopwn.test`

~~~quiz
title: 站内私信
kind: flag
prompt: |
  提交校园门户私信正文中的完整 Flag。
hint: 从普通学生账户能够看到的消息与会话资料入手，留意记录与账户之间的关系。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: 教师工作区
kind: flag
prompt: |
  提交教师工作区中显示的完整 Flag。
hint: 作业提交与批改是学生和教职工共同使用的业务流程，留意文件预览在不同角色之间的流转。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: 校务报表
kind: flag
prompt: |
  提交校务管理后台报表中的完整 Flag。
hint: 注意学校管理人员在正常审核流程中会执行哪些操作，以及这些操作如何影响账户和公告。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: 门户服务账户
kind: flag
prompt: |
  提交门户服务账户持有的完整 Flag。
hint: 应用访问能力建立后，继续检查服务进程的运行身份及其可访问的本地资源。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
hint: 区分应用账户和操作系统账户，检查内部服务是否复用了身份信息。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: 内部维护账户
kind: flag
prompt: |
  提交内部维护账户持有的完整 Flag。
hint: 检查系统维护工具、脚本及其文件权限，关注不同用户对执行内容的影响。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
hint: 最后审查高权限服务管理工具对配置与加载行为的校验边界。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
