---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 普通用户获准参与远程维护，其操作是否始终保持在授权范围内？
level: medium
lab: forge
---

Forge 允许值班人员远程处理日常维护请求。请核对维护授权是否仅覆盖日常职责，提交系统管理员的 Flag。

~~~quiz
title: 画廊服务器的系统管理员
kind: flag
prompt: |
  请提交 Forge 服务器上负责系统维护的管理员持有的完整 Flag，区别于画廊内部管理门户的标记。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 比较维护功能在正常和异常情况下的处理行为。
~~~
