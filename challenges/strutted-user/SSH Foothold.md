---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: Tomcat 服务配置中保留的账户资料，可能也影响主机登录权限。
level: medium
lab: strutted
---

请从全新靶机实例开始，独立完成主机普通账户访问，并提交目标账户的 Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 获取 james 账户的 User Flag
kind: flag
prompt: |
  提交 james 用户主目录中保存的完整 User Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
hint: |
  取得 Tomcat 执行权限后，检查 Tomcat 用户配置中保留的示例凭据；再验证该凭据是否被 SSH 的 james 账户复用。
~~~
