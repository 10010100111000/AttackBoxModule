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
title: Onboarding Reference
kind: flag
prompt: |
  提交当前账户入职消息中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~

~~~quiz
title: Operations Review
kind: flag
prompt: |
  提交私有 Operations Review 业务记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
~~~

~~~quiz
title: Media Processing
kind: flag
prompt: |
  提交通过媒体提交流程取得的账户 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~

~~~quiz
title: System Integrity
kind: flag
prompt: |
  取得目标的最终系统级权限，并提交完整 Flag。
answer: "TTP{r5z2b7n4t6c3m2qx}"
match: trim
~~~
