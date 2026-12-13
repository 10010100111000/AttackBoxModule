---
category: Linux Privilege Escalation
tags:
  - Memory Corruption
summary: 内部组件发出完整性告警，请核对工作区和系统权限。
level: hard
lab: overgraph
---

员工工作区的一项内部服务报告了完整性异常。请检查各项业务职责与系统权限，分别提交入职、运营复核、媒体处理和系统完整性四项结果。

~~~quiz
title: 新员工入职消息
kind: flag
prompt: |
  请提交当前工作区账户收到的入职消息中保存的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: 运营团队的内部复核记录
kind: flag
prompt: |
  请提交私有 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~

~~~quiz
title: 媒体处理账户
kind: flag
prompt: |
  请提交与媒体处理记录关联的账户所持有的完整 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~

~~~quiz
title: 工作区服务器的系统管理员
kind: flag
prompt: |
  请提交工作区主机系统管理员持有的完整 Flag。
answer: "TTP{r5z2b7n4t6c3m2qx}"
match: trim
~~~
