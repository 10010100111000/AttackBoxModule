---
category: Linux Fundamentals
tags:
  - OpenSSH
  - Credential Reuse
  - Linux User
summary: The deployment service account still needs its quarterly access review.
level: medium
lab: principal
---

The Principal employee portal contains information about the people and services that keep the platform running. Continue from the administrator-access stage and determine whether the information available to you is sufficient to access the deployment host.

**Access:** HTTP on TCP/8080 and OpenSSH on TCP/22.

~~~quiz
title: Principal User Flag
kind: flag
prompt: |
  使用管理员配置中发现的凭据，通过真实 OpenSSH 登录 svc-deploy，读取并提交 User Flag。
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
~~~
