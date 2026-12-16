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
summary: Guardian University 校园门户与校内服务安全评估。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。教职工审阅、学校管理和内部维护流程也依赖同一套环境中的账户与服务。

请使用提供的普通账户探索校园门户及相关校内服务，并完成下列任务。

**初始访问入口：** `http://<靶机 IP>:80/`。Apache 的第一个虚拟主机直接提供公开校园主页，因此无需预先配置 hosts。主页链接会显示 Student Portal 的独立主机名；进入门户后，再根据页面线索和服务枚举发现 Gitea 等后续站点，并在确有需要时映射发现的主机名。SSH/22 在取得有效系统凭据后使用。

~~~quiz
title: University Record 01
kind: flag
prompt: |
  提交校园通信业务阶段取得的完整 Flag。
hint: 先从公开门户进入 Student Portal；帮助页说明了新生初始密码，公开页面也能找到学生编号线索。登录后查看通讯录中的联系人链接，留意链接携带的用户编号，并尝试读取不包含当前学生的两名员工之间的会话。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: University Record 02
kind: flag
prompt: |
  提交教学工作区阶段取得的完整 Flag。
hint: 作业提交与批改是学生和教职工共同使用的业务流程，留意文件预览在不同角色之间的流转。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: University Record 03
kind: flag
prompt: |
  提交学校管理业务阶段取得的完整 Flag。
hint: 注意学校管理人员在正常审核流程中会执行哪些操作，以及这些操作如何影响账户和公告。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: University Record 04
kind: flag
prompt: |
  提交门户服务身份阶段取得的完整 Flag。
hint: 应用访问能力建立后，继续检查服务进程的运行身份及其可访问的本地资源。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
match: trim
~~~

~~~quiz
title: University Record 05
kind: flag
prompt: |
  提交普通系统账户阶段取得的完整 Flag。
hint: 区分应用账户和操作系统账户，检查内部服务是否复用了身份信息。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: University Record 06
kind: flag
prompt: |
  提交内部维护账户阶段取得的完整 Flag。
hint: 检查系统维护工具、脚本及其文件权限，关注不同用户对执行内容的影响。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~

~~~quiz
title: University Record 07
kind: flag
prompt: |
  提交目标容器 Root 阶段取得的完整 Flag。
hint: 最后审查高权限服务管理工具对配置与加载行为的校验边界。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
