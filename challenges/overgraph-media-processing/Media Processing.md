---
category: Web Security
tags:
  - SSRF
summary: 媒体提交仍在等待处理，运营人员需要核实记录归属。
level: hard
lab: overgraph
---

员工提交的媒体资料迟迟没有处理结果。请检查账户开通、运营复核和媒体处理三项业务，分别提交对应的记录标识。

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
  通过媒体提交流程取得下一阶段的账户访问权限，并提交该账户保存的完整 Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
~~~
