---
category: Linux Fundamentals
tags:
  - SQL Injection
  - File Disclosure
  - Credential Reuse
  - SSH
summary: "赛事应用与主机账户承担不同职责，请确认应用侧访问是否影响普通用户的安全。"
level: medium
lab: union
---

本题从靶机初始状态开始。请先从公开资格查询功能入手，独立取得 UHC Token，并通过正常资格验证流程开放当前客户端的 SSH 访问。随后检查应用配置文件的读取边界，确认其中的数据库凭据是否被系统账户重复使用，并验证能否通过 SSH 登录取得主机普通用户的 Flag。

**访问入口：** `http://<靶机 IP>:80/`。无需先完成 UHC Qualifier Challenge，也无需继承其他题目的会话或靶机状态。

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{llta4fodpet5jrox}"
match: trim
hint: 区分业务账户资料与系统账户的访问条件。先确认资格验证如何开放 SSH，再检查应用配置与主机账户之间是否复用了凭据。
~~~
