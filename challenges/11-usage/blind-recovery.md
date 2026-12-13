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

**访问准备**

公开 Web 服务开放在 TCP 80。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

**任务**

完成对账户恢复功能的安全评估，取得与受保护账户记录相关的数据库 Flag。

```quiz
title: 博客账户资料
kind: flag
prompt: |
  请提交 Daily Blogs 账户记录中保存的完整数据库 Flag。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
```
