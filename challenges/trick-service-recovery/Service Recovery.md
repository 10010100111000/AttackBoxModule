---
summary: "普通用户能够参与系统维护，这些日常职责是否授予了超出预期的权限？"
level: hard
lab: trick
---

本题接续 Trick 的普通系统用户阶段。运维团队允许该账户参与部分维护工作，请审查其授权范围和服务维护流程，完成系统管理员阶段的验证。

可以复用同一靶机前序练习已取得的普通用户访问。

```quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 比较维护资料的管理权限和维护操作的实际执行身份。
```
