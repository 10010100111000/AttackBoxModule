---
summary: "A typography studio offers a public font generator and a private client validation portal. Their delivery workflows share more than the interfaces suggest."
level: medium
lab: variatype
category: Web Security
tags:
  - File Upload
  - Path Traversal
  - Command Injection
---

VariaType builds variable fonts for independent designers and product teams. The public studio site provides a font-generation service, while clients use a separate portal to review validation results and collect deliveries.

The studio has recently received several unusual font submissions. Review the publicly available services and follow the normal client workflow. Determine whether the processing environment and its maintenance boundaries protect the studio's client data and systems.

**Access:** HTTP on port 80. Add both `variatype.test` and `portal.variatype.test` to your hosts file, pointing to the target.

~~~quiz
title: 获取字体处理操作员的 Flag
kind: flag
prompt: |
  提交字体处理操作员账户持有的完整 Flag。
answer: "TTP{vty4m6q2p7k3d5wx}"
match: trim
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统管理员账户持有的完整 Flag。
answer: "TTP{r7d2k5m9x4q6v3pz}"
match: trim
~~~
