---
category: Web Security
tags:
  - Path Traversal
  - Password Cracking
  - SSH
summary: 一份普通的邮轮预订记录，背后还连接着开发团队的工作空间。
level: easy
lab: titanic
---

Titanic Ocean Lines 提供在线航程预订服务。乘客可以提交姓名、联系方式、出发日期和舱位信息，并保存自己的预订摘要。

请从公开预订页面开始，检查票据处理与开发服务之间的数据边界，进一步确认开发账户是否能够用于正常的远程登录。

**访问入口：** http://titanic.htb/

~~~quiz
title: 获取开发者账户的 Flag
kind: flag
prompt: |
  完成初始访问并取得 developer 账户的完整 Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~
