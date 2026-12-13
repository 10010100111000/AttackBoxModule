---
category: Web Security
tags:
  - Command Injection
summary: 管理员需要定期备份团队文档，请检查备份业务与应用运行权限的边界。
level: medium
lab: nocturnal
---

Nocturnal 的管理员定期备份团队文档。请评估备份业务涉及的应用权限，提交应用服务账户的 Flag。

```quiz
title: 文档备份服务的运行账户
kind: flag
prompt: |
  请提交 Nocturnal 应用服务账户持有的完整 Flag。此项与团队文档中的标记分开判定。
answer: "TTP{n52sjboqoin3oc4k}"
match: trim
hint: 观察正常备份操作的输入、处理结果和运行权限。
```
