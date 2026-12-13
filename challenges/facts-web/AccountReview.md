---
category: Linux Fundamentals
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "除了看文章，注册读者还可以维护自己的资料。"
level: easy
lab: facts
---

# 站点账户

Facts 是一个分享趣味知识的网站。读者可以浏览文章、注册账户和编辑个人资料。编辑负责整理文章，管理站点内容。

~~~quiz
title: 内容管理后台
kind: flag
prompt: |
  提交内容管理后台中的完整 Flag。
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
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
