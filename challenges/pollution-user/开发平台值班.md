---
category: Linux Fundamentals
level: hard
lab: pollution
summary: 平台维护窗口出现异常。请调查相关服务的运行边界，并取得应用维护账户的访问权限。
tags:
  - XXE
  - Business Logic
  - Password Cracking
  - LFI
---

# 开发平台值班

Collect 的平台维护团队发现一项异常操作。调查相关服务的运行方式与访问边界，确认能否取得维护账户的访问权限。

~~~quiz
title: 权限审查记录
kind: flag
prompt: |
  提交本次调查中发现的完整业务 Flag。
answer: "TTP{p3w7x2m5n6q4r7vy}"
match: trim
hint: |
  检查员工讨论区中与 API 管理有关的主题和附件，再观察 XML 集成功能如何处理外部资源。比较不同应用对共享会话的验证方式。
~~~

~~~quiz
title: 获取应用维护账户的 Flag
kind: flag
prompt: |
  提交在应用维护账户权限范围内读取的完整 User Flag。
answer: "TTP{a6d4k2m7q5r7v3xz}"
match: trim
hint: |
  取得应用执行能力后，检查目标上的 PHP-FPM Pool、运行账户与监听地址。比较不同 Pool 处理请求时的身份差异，确认是否存在可跨越的执行身份边界。
~~~
