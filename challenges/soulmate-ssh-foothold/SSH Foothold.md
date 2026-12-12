---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: "服务身份资料的暴露是否会影响普通系统账户的访问边界？"
level: easy
lab: soulmate
---

Soulmate 将业务服务和个人账户分开管理。请核对普通主机账户的访问范围，提交 User Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 比较业务身份与主机账户的访问条件。
~~~
