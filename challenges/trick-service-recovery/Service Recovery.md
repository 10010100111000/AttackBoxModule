---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 普通用户能够参与系统维护，这些日常职责是否授予了超出预期的权限？
level: hard
lab: trick
---

Trick 的值班人员需要在业务中断时恢复服务。请检查这项维护授权是否超出值班职责，提交系统管理员的 Flag。

```quiz
title: 业务服务器的系统管理员
kind: flag
prompt: |
  请提交 Trick 主机系统管理员持有的完整 Root Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 比较维护资料的管理权限和维护操作的实际执行身份。
```
