---
category: Linux Fundamentals
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 知识站点的管理权限会影响主机用户的个人资料吗？
level: easy
lab: facts
---

Facts 的内容团队在后台维护文章、用户资料和站点设置。请核对站点管理权限与主机账户的关系，分别提交站点管理和普通用户的 Flag。

~~~quiz
title: 知识网站管理区
kind: flag
prompt: |
  请提交 Facts 内容管理后台中保存的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 确认账户身份属性
kind: question
prompt: |
  根据已完成的账户权限审查，提交决定账户业务身份的属性名。
answer: "role"
match: trim
~~~

~~~quiz
title: 识别站点文件存储接口
kind: question
prompt: |
  根据已完成的文件服务审查，提交该服务采用的接口标准名称。
answer: "S3"
match: trim
~~~

~~~quiz
title: 确认内部资料的存储分区
kind: question
prompt: |
  提交你在对象存储审查中确认的内部容器标识。
answer: "internal"
match: trim
~~~

~~~quiz
title: 确认 SSH 登录身份
kind: question
prompt: |
  提交你在主机侧访问验证中观察到的普通 Linux 账户名。
answer: "trivia"
match: trim
~~~

~~~quiz
title: 知识网站的主机用户
kind: flag
prompt: |
  请提交 Facts 服务器上普通系统用户持有的完整 Flag。此项与站点管理资料中的标记分开判定。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
