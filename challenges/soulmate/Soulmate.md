---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - File Upload
  - SSH
summary: 社区网站、文件协作与系统维护由不同身份负责，请检查这些业务之间的权限边界。
level: medium
lab: soulmate
---

Soulmate 为成员提供社区资料维护功能，并由运营团队管理文件和主机服务。请从对外服务与普通业务操作开始，审查社区和运维身份的访问范围。

本题在同一台靶机上考察文件服务管理、社区应用、服务身份资料、普通系统用户和系统管理员五个目标。各专项练习可以复用对应阶段。

~~~quiz
title: 文件协作平台管理区
kind: flag
prompt: |
  请提交 Soulmate 文件服务管理区中的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较文件门户的普通访问与管理功能的授权条件。
~~~

~~~quiz
title: 社区网站运行账户
kind: flag
prompt: |
  请提交运行 Soulmate 社区网站的服务账户持有的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较文件业务与社区业务对同一主机资源的访问范围。
~~~

~~~quiz
title: 服务身份资料
kind: flag
prompt: |
  请提交 Soulmate 服务身份资料中保存的完整 Flag。此项按资料内容判定，区别于网站运行账户的标记。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 留意服务运行资料的可见范围。
~~~

~~~quiz
title: 社区主机的普通用户
kind: flag
prompt: |
  请提交 Soulmate 主机上普通用户个人账户持有的完整 User Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 区分业务服务账户与主机账户的身份边界。
~~~

~~~quiz
title: 社区主机的系统管理员
kind: flag
prompt: |
  请提交 Soulmate 服务器的系统管理员持有的完整 Root Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 普通用户立足后，继续审查本地服务的身份与授权。
~~~
