---
category: Linux Fundamentals
tags:
  - SSH
  - Path Traversal
  - Password Cracking
  - Credential Reuse
summary: 梳理业务服务之间的账户资料与凭据边界，最终取得普通 Linux 用户的 SSH 访问权限。
level: medium
lab: heal
---

Heal 这台主机同时承载着简历业务和用户反馈服务。两边各自保存着账户与数据，但服务之间的边界未必像页面呈现得那么清楚。顺着主机对外提供的服务查下去，找到通往普通本地账户的入口。

~~~quiz
title: 应用服务端执行权限
kind: flag
prompt: |
  提交在应用服务端取得执行权限后读取到的完整 Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~

~~~quiz
title: 普通用户的个人目录
kind: flag
prompt: |
  提交通过 SSH 登录目标普通账户后，从其个人目录中取得的完整 Flag。
hint: 简历导出的应用数据可能包含账户验证资料。确认记录的哈希格式，并判断调查服务使用的身份是否与其他账户存在关联。
answer: "TTP{c4n7p2w5r6x3m7qa}"
match: trim
~~~
