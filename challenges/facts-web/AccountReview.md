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
title: 账户角色
kind: question
prompt: |
  账户资料中，哪个字段表示用户在网站中的业务角色？只填字段名。
answer: "role"
match: trim
hint: |
  区分显示名称和决定用户职责的字段。
~~~

~~~quiz
title: 对象存储接口
kind: question
prompt: |
  站点使用的对象存储服务兼容哪种 Amazon 存储接口？请填写常用缩写。
answer: "S3"
match: ignore-case
hint: |
  兼容的接口名称与实际部署的软件名称可能不同。
~~~

~~~quiz
title: 内部资料的存储桶
kind: question
prompt: |
  保存内部资料的存储桶叫什么？只填桶名。
answer: "internal"
match: trim
hint: |
  存储桶中可以包含多个对象。对象名称和桶名是两个层级。
~~~

~~~quiz
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
