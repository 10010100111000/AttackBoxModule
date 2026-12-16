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

赛事平台正在核对参赛资格与主机账户之间的访问关系。你拿到的只有目标主机信息，需要自行确认公开服务和账户配置是否存在关联。

~~~quiz
title: UHC Qualifier Flag
kind: flag
prompt: |
  提交资格验证流程中取得的完整 UHC Token。
answer: "UHC{a22c70eda421a5a85a717e713de61e91}"
match: trim
hint: |
  从目标主机的公开服务开始，检查资格查询功能如何处理不同的选手记录。
~~~

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{llta4fodpet5jrox}"
match: trim
hint: 区分业务账户资料与系统账户的访问条件。先确认资格验证如何开放 SSH，再检查应用配置与主机账户之间是否复用了凭据。
~~~
