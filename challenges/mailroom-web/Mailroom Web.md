---
category: Web Security
tags:
  - XSS
  - NoSQL Injection
  - Command Injection
  - Information Disclosure
summary: "Mailroom 正在内测企业邮件中继与员工诊断门户，安全团队希望评估其外部联系表单与内部员工门户的访问边界。"
level: hard
lab: mailroom
---

Mailroom 为企业客户提供 SMTP 中继与邮件归档服务，并在内网部署了员工诊断门户（`staff.mailroom.htb`）与内部代码仓库（`git.mailroom.htb`）。

访问入口：`http://<靶机IP>/`。

~~~quiz
title: 员工门户用户查询接口
kind: question
prompt: |
  在内部代码仓库 `mailroom/staff-portal` 中，用于根据邮箱与密码查询员工记录的 POST API 路径是什么？
answer: "/api/lookup"
match: ignore-case
~~~

~~~quiz
title: 获取 Matthew 用户 Flag
kind: flag
prompt: |
  利用员工门户的诊断功能获取 `/home/matthew/user.txt` 中的完整 Flag。
answer: "flag{mailroom_user_matthew_8f3a1c2d}"
match: trim
hint: |
  结合公开联系表单与员工门户的查询逻辑获取员工凭据，登录后在 `/inspect` 中绕过字符过滤读取目标文件。
~~~
