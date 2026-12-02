---
summary: 从网络服务信息收集中寻找业务系统和 Linux 账户之间的关联。
level: easy
lab: underpass
---

# Underpass — 服务枚举

目标主机包含除常规 TCP 应用外的其他网络服务。从服务信息开始调查，建立普通用户访问途径。

~~~quiz
title: User Flag
kind: flag
prompt: |
  识别目标服务及其关联的业务账户信息，取得 Linux 普通用户访问后提交 User Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 完整枚举 UDP 服务提供的系统描述信息，结合实际 Web 入口进行判断。
~~~
