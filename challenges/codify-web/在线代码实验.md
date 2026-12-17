---
category: Web Security
tags:
  - Sandbox Escape
  - Password Cracking
summary: 一个在线 JavaScript 实验平台允许访客提交代码运行，并承诺将每次执行限制在隔离环境中。
level: easy
lab: codify
---

Codify 提供在线 JavaScript 实验环境。请从公开站点开始，检查代码执行服务的安全边界，并通过真实利用取得目标主机上的普通用户访问权限。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 在线代码实验使用的 vm2 版本
kind: question
prompt: |
  Codify 的 About 页面显示，在线代码实验服务使用的 vm2 版本是多少？
answer: "3.9.16"
match: trim
hint: |
  在服务介绍页面核对平台说明的运行时依赖版本。
~~~

~~~quiz
title: 取得目标普通用户的访问标记
kind: flag
prompt: |
  请提交通过本题利用路径取得的普通用户个人目录中 `user.txt` 文件的完整内容。
answer: "TTP{m5q7n4c2r6t3v5ka}"
match: trim
hint: |
  验证代码执行服务的隔离边界是否可靠，再结合实际取得的访问权限调查主机上的可读数据。
~~~
