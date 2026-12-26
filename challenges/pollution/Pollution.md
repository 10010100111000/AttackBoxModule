---
category: Linux Privilege Escalation
level: hard
lab: pollution
summary: 一次内部集成事故暴露了多层服务之间的信任关系。请查明事故影响范围，并确认目标主机的最高权限边界。
tags:
  - XXE
  - Business Logic
  - Password Cracking
  - LFI
  - Prototype Pollution
---

# 集成平台事故复盘

Collect 的集成平台发生了一次跨服务安全事故，部分业务资料与系统访问记录出现异常。请调查这起事件，确认可能受到影响的权限边界，并最终取得目标容器内的最高权限。

~~~quiz
title: 权限审查记录
kind: flag
prompt: |
  完成本次权限调查，提交取得的完整业务 Flag。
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

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限，并提交完整 Root Flag。
answer: "TTP{r4t7c2v7m5k7q3xz}"
match: trim
hint: |
  取得应用维护账户访问后，检查内部服务的接口文档与消息处理功能，关注请求数据如何合并进消息对象，以及后续调用如何使用该对象。
~~~
