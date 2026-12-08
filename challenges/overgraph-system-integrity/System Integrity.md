---
category: Linux Privilege Escalation
tags:
  - Memory Corruption
summary: An internal component has raised an unexpected integrity warning.
level: hard
lab: overgraph
---

An integrity alert has been raised against one of the platform's internal components. Continue from the previous stage and determine whether the affected process respects the privilege boundary it was designed to enforce. Retrieve the final validation value.

**Access:** Continue using the same target and the access established in the previous stage.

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
