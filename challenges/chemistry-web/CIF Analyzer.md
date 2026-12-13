---
category: Web Security
tags:
  - Command Injection
summary: Chemistry 提供 CIF 晶体结构上传与分析服务，请检查文件处理链路的安全性。
level: easy
lab: chemistry
---

Chemistry 的研究人员通过 CIF Analyzer 上传和分析晶体结构文件。请核对文件处理服务的权限，提交应用主机用户阶段的 Flag。

~~~quiz
title: 晶体分析服务器的用户账户
kind: flag
prompt: |
  请提交 CIF Analyzer 所在主机上普通用户持有的完整 User Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~
