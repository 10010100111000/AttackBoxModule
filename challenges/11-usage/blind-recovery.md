---
category: Web Security
tags:
  - SQLi
summary: Daily Blogs 提供账户恢复服务。检查这项公开功能在处理账户信息时是否遵守预期的隐私边界。
level: hard
lab: usage
---

Daily Blogs 允许访客提交账户邮箱以申请恢复服务。系统会根据请求返回处理结果。

请从公开账户恢复流程开始，评估它如何处理用户提交的信息，以及这些响应是否会暴露超出预期的数据。

**访问入口：** `http://<TARGET_IP>:80/`。在 AttackBox 的 hosts 文件中先将 `usage.trytopwn.test` 映射到平台提供的目标 IP。

**任务**

完成对账户恢复功能的安全评估，取得与受保护账户记录相关的数据库 Flag。

~~~quiz
title: Blind Recovery
kind: flag
prompt: |
  提交账户记录中保存的完整数据库 Flag。
hint: |
  对比已注册邮箱和不存在邮箱的正常恢复响应，再观察输入条件改变时响应是否稳定变化。也可以比较条件成立与不成立时的响应时间。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
~~~
