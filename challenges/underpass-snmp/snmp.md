---
summary: 从网络服务信息收集中寻找业务系统和 Linux 账户之间的关联。
level: easy
lab: underpass
---

# Underpass — 服务枚举

这是一道基于 Underpass 同一靶机的专项练习。目标不止提供常见的 TCP 服务；请从网络服务和业务信息调查开始，独立确定可用的普通用户访问途径。本题复用综合题的 User Flag，不会额外创建靶机实例。

~~~quiz
title: User Flag
kind: flag
prompt: |
  识别目标服务及其关联的业务账户信息，取得 Linux 普通用户权限，读取其主目录中的 `user.txt` 并提交 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 完整枚举 UDP 服务提供的系统描述信息，结合实际 Web 入口进行判断。
~~~
