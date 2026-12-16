---
category: Linux Privilege Escalation
tags:
  - IDOR
  - XSS
  - CSRF
  - LFI
  - Password Cracking
  - SSH
  - Sudo
summary: Guardian University 校园门户与校内服务安全评估。
level: hard
lab: guardian
---

Guardian University 的学生门户提供课程、作业、成绩和站内通信。教职工审阅、学校管理和内部维护流程也依赖同一套环境中的账户与服务。

请从平台提供的目标开始进行安全评估，调查校园门户与校内服务之间的信任边界，并最终取得目标容器的 root 权限。

~~~quiz
title: 校园通信记录
kind: flag
prompt: |
  提交通过校园通信功能读取员工私有会话后取得的完整 Flag。
hint: 先从公开门户进入 Student Portal；帮助页说明了新生初始密码，公开页面也能找到学生编号线索。登录后查看通讯录中的联系人链接，留意链接携带的用户编号，并尝试读取不包含当前学生的两名员工之间的会话。
answer: "TTP{guardian_chat_6f2a9c4e1b8d3075}"
match: trim
~~~

~~~quiz
title: 讲师工作区记录
kind: flag
prompt: |
  提交通过讲师工作区取得的完整 Flag。
hint: 作业提交与讲师审阅使用同一工作簿文件。关注预览功能如何呈现工作簿内容，以及讲师浏览器的登录状态。
answer: "TTP{guardian_lecturer_91b7d3e5a2c6084f}"
match: trim
~~~

~~~quiz
title: 管理员操作记录
kind: flag
prompt: |
  提交完成管理员权限操作后取得的完整 Flag。
hint: 关注管理员审阅公告时浏览器实际访问的内容，以及该浏览器权限下能够执行的账户管理操作。
answer: "TTP{guardian_admin_4c8e2f6a9d1b7053}"
match: trim
~~~

~~~quiz
title: Web 服务身份记录
kind: flag
prompt: |
  提交以 Web 服务进程身份执行操作后取得的完整 Flag。
hint: 管理员报表页提供不同报表视图。比较正常报表请求与报表选择参数，检查服务端如何加载所选内容，以及加载过程使用的运行身份。
answer: "TTP{guardian_web_2d7f5a9c3e1b6048}"
match: trim
~~~

~~~quiz
title: SSH 用户身份记录
kind: flag
prompt: |
  提交通过 SSH 取得普通系统用户身份后读取的完整 Flag。
hint: 从 Web 服务取得本地配置和数据库资料后，检查账户密码哈希与盐值，判断是否能够恢复用于 SSH 的凭据。
answer: "TTP{guardian_user_8f4c1d7a2b6e9c03}"
match: trim
~~~

~~~quiz
title: 维护账户记录
kind: flag
prompt: |
  提交取得内部维护账户身份后读取的完整 Flag。
hint: 检查系统维护工具、脚本及其文件权限，关注不同用户对执行内容的影响。
answer: "TTP{guardian_mark_5a1e8d3c7f204b96}"
match: trim
~~~

~~~quiz
title: 目标容器 Root
kind: flag
prompt: |
  提交以 root 身份读取目标容器 Root Flag 后取得的完整内容。
hint: 最后审查高权限服务管理工具对配置与加载行为的校验边界。
answer: "TTP{guardian_root_3b7e1a9d5c2f8046}"
match: trim
~~~
