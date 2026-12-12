---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: 赛事应用与主机账户承担不同职责，请确认应用侧访问是否影响普通用户的安全。
level: medium
lab: union
---

UHC 赛事平台分别管理选手资料和主机账户。请核对两类身份的权限，提交普通系统用户的 Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{llta4fodpet5jrox}"
match: trim
hint: 区分业务账户资料与系统账户的访问条件。
~~~
