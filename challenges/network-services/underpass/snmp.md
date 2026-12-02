---
summary: 枚举 SNMP 和真实 RADIUS 用户数据以取得 SSH 普通用户访问。
level: easy
lab: underpass
---

# Underpass — SNMP 枚举与 SSH

~~~quiz
title: User Flag
kind: flag
prompt: |
  调查 UDP 服务，识别其指向的实际管理应用，获取普通用户 SSH 登录能力后提交 User Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 使用 SNMPv2c 枚举 system MIB，不必在线爆破密码。
~~~
