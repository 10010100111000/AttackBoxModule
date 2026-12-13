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
