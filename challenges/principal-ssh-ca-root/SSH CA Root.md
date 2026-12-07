---
category: Linux Privilege Escalation
tags:
  - OpenSSH
  - SSH Certificate
  - Certificate Authority
  - Linux Permissions
summary: The platform's deployment access still needs its final security review.
level: medium
lab: principal
---

You have a shell as the Principal deployment service account. The quarterly review is still incomplete, and the platform's highest-level system record remains inaccessible. Determine whether your current access can be extended to complete the review.

**Access:** Existing OpenSSH session as svc-deploy.

~~~quiz
title: Principal Root Flag
kind: flag
prompt: |
  利用真实 SSH User CA 配置取得 root 证书登录，读取并提交 Root Flag。
answer: "TTP{r6n3q7v2m5c4p7x2}"
match: trim
~~~
