---
category: Linux Fundamentals
tags:
  - SQLite
  - SSH
summary: "报告服务和主机账户分属不同职责，请确认应用侧访问是否影响普通用户的安全。"
level: medium
lab: conversor
---

请从公开网站开始，重新完成应用服务阶段的调查，再检查应用数据中的账户记录与主机本地账户之间的关系，验证恢复出的凭据是否也能访问 SSH，并提交普通系统用户阶段的 Flag。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名；后续 SSH 服务位于 TCP 22。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{92280af41d90110f}"
match: trim
hint: 检查应用数据库中的账户记录与密码摘要，并验证恢复出的凭据是否也适用于主机 SSH 登录。
```
