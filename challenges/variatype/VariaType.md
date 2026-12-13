---
summary: "客户验收之前，一套字体要经过制作和交付两个环节。"
level: medium
lab: variatype
category: Linux Privilege Escalation
tags:
  - File Upload
  - Path Traversal
  - Command Injection
  - Cron
  - Sudo
---

# 字体交付

VariaType 为客户制作可变字体。客户提交字体素材后，可以在交付前查看处理结果，确认字体是否符合要求。

~~~quiz
title: 字体处理操作员
kind: flag
prompt: |
  提交字体处理操作员账户持有的完整 Flag。
answer: "TTP{vty4m6q2p7k3d5wx}"
match: trim
hint: |
  提交字体的客户和负责处理任务的操作员是不同角色。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{r7d2k5m9x4q6v3pz}"
match: trim
~~~
