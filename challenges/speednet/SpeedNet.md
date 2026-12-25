---
category: Web Security
tags:
  - IDOR
  - Authentication Bypass
summary: 一家网络服务商的客户门户存在账户信息与身份验证方面的异常。调查这些异常是否足以影响账单数据的保密性。
level: easy
lab: speednet
---

SpeedNet 的客户门户提供账户注册、个人资料管理、流量统计和账单查询。最近有人报告，某些账户数据似乎不完全受用户身份限制。你可以注册普通账户，在不影响其他客户正常业务的前提下核查这一问题。

服务还提供了测试邮箱 `test@email.htb`，可通过 `/emails/` 查看该地址收到的邮件。请从一个新账户开始，分析门户的身份与数据访问边界，最终取得 Web Flag。

**门户入口：** `http://<靶机IP>/`

~~~quiz
title: Web Flag
kind: flag
prompt: 提交从 SpeedNet 门户取得的完整 Web Flag。
answer: "TTP{q7m2k5x3v6n4p2zc}"
match: trim
hint: |
  从普通账号的正常操作入手，留意 API 的用户标识参数，以及密码恢复与二次验证的实现差异。
~~~
