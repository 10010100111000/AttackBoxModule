---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: "服务身份资料的暴露是否会影响普通系统账户的访问边界？"
level: easy
lab: soulmate
---

本题接续 Soulmate 的服务身份资料审查。请确认调查中发现的账户信息是否影响主机普通用户的安全，并验证实际身份与权限范围。

提交主机普通用户阶段的 Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 比较业务身份与主机账户的访问条件。
~~~
