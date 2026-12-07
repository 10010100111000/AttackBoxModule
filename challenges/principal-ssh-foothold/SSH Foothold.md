---
category: Linux Fundamentals
tags:
  - OpenSSH
  - Credential Reuse
  - Linux User
summary: The administrator portal exposes a deployment credential that is also accepted by a Linux service account.
level: medium
lab: principal
---

The Principal employee portal contains information about service accounts used by the deployment team. Continue from the administrator-access stage and determine whether the exposed configuration helps establish a host session.

**Access:** HTTP on TCP/8080 and OpenSSH on TCP/22.

~~~quiz
title: Principal User Flag
kind: flag
prompt: |
  使用管理员配置中发现的凭据，通过真实 OpenSSH 登录 svc-deploy，读取并提交 User Flag。
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
~~~
