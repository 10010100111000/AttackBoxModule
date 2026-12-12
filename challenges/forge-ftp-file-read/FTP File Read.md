---
category: Web Security
tags:
  - SSRF
summary: 内部运营业务需要使用文件资料，请确认其访问范围是否受到适当限制。
level: medium
lab: forge
---

Forge 的运营人员需要调阅内部文件。请检查画廊的文件访问范围，提交内部文件资料中的 Flag。

~~~quiz
title: 获取内部文件资料中的 Flag
kind: flag
prompt: |
  提交内部文件资料中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较不同业务功能能够接触的资料范围。
~~~
