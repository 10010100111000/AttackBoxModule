---
category: Linux Fundamentals
tags:
  - XXE
  - Credential Reuse
  - SSH
summary: 漏洞报告门户会解析外部提交的 XML。检查读取到的应用配置是否也影响主机账户的访问边界。
level: easy
lab: bountyhunter
---

Bounty Hunters 邀请研究人员试用新的漏洞报告门户。试用人员可以提交报告，团队则会在后台检查内容并联系报告提交者。

~~~quiz
title: 获取 development 用户的 User Flag
kind: flag
prompt: |
  取得 development 用户的主机访问权限后，提交其主目录中保存的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  观察报告表单如何提交编码后的 XML，以及后台如何解析报告内容。确认外部实体是否会被解析后，再检查应用配置中的凭据是否被 development 的 SSH 账户复用。
~~~
