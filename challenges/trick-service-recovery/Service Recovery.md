---
summary: "普通用户能够参与系统维护，这些日常职责是否授予了超出预期的权限？"
level: hard
lab: trick
---

请从分配的靶机初始状态开始，自行侦察并完成必要的应用与主机访问路径。取得普通 Linux 用户立足点后，审查运维团队授予该账户的维护权限及服务维护流程，完成系统管理员阶段的验证。题面不预先提供域名、端口清单、服务入口或账户凭据。

```quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: 比较维护资料的管理权限和维护操作的实际执行身份。
```
