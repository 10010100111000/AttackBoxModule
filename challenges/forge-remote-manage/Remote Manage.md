---
summary: "普通用户获准参与远程维护，其操作是否始终保持在授权范围内？"
level: medium
lab: forge
---

本题接续 Forge 的主机普通用户阶段。请审查系统维护功能及其实际运行权限，验证普通用户与系统管理员之间的边界。

可以复用 SSH Foothold 中已经取得的普通用户访问。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 比较维护功能在正常和异常情况下的处理行为。
~~~
