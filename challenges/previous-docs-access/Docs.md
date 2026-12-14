---
category: Web Security
tags:
  - Authentication Bypass
summary: The documentation portal is reserved for signed-in developers. Verify whether the boundary is as reliable as the team believes.
level: medium
lab: previous
---

PreviousJS keeps its developer documentation behind an account sign-in. The public site is available, but the guides and examples are intended for registered project members.

Review the documentation portal and submit the verification value displayed there.

**Access:** `http://<TARGET_IP>:80/`. If the application returns an absolute redirect to a hostname, inspect the `Location` header and resolve only the hostname actually observed.

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  提交受保护文档门户展示的完整 Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
~~~
