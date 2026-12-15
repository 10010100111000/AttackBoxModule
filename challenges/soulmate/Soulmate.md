---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
  - Credential Discovery
  - SSH
  - Linux Privilege Escalation
summary: "社区网站、文件协作与系统维护由不同身份负责，请检查这些业务之间的权限边界。"
level: medium
lab: soulmate
---
Soulmate 为成员提供社区资料维护功能，并由运营团队管理文件和主机服务。请从对外服务开始，审查文件门户、社区应用、服务身份资料、主机账户与系统服务之间的权限边界。

本题包含五个连续 Flag 目标，完整利用链从靶机初始状态开始。也可以分别使用五道专项 Challenge 学习各阶段；专项题彼此独立，不要求先完成其他 Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取文件服务管理区的 Flag
kind: flag
prompt: |
  提交文件服务管理区对应的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较文件门户的普通访问与管理功能的授权条件。
~~~

~~~quiz
title: 获取社区应用服务的 Flag
kind: flag
prompt: |
  提交社区应用服务阶段对应的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较文件业务与社区业务对同一主机资源的访问范围。
~~~

~~~quiz
title: 获取服务身份资料中的 Flag
kind: flag
prompt: |
  提交服务身份资料中保存的完整 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 留意服务运行资料的可见范围。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 区分业务服务账户与主机账户的身份边界。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 普通用户立足后，继续审查本地服务的身份与授权。
~~~
