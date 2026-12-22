---
category: Web Security
tags:
  - XSS
  - NoSQLi
  - Command Injection
  - Information Disclosure
summary: "Mailroom 正在内测企业邮件中继服务，安全团队希望在上线前评估其 Web 入口与内部关联应用的访问边界。"
level: hard
lab: mailroom
---

Mailroom 为企业客户提供 SMTP 中继与邮件归档服务。在正式上线前，请对目标 Web 应用开展安全评估，排查公开入口、关联站点与认证边界中的潜在风险。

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
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中保存的完整 Flag。
answer: "TTP{mailroom_user_matthew_8f3a1c2d}"
match: trim
hint: |
  留意页面底部提到的内部子域名与公开联系表单的处理流程，结合内部代码仓库中的查询与诊断逻辑绕过输入限制。
~~~
