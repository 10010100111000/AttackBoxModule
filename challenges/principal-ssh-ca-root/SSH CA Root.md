---
category: Linux Privilege Escalation
tags:
  - OpenSSH
  - SSH Certificate
  - Certificate Authority
  - Linux Permissions
summary: A deployment group can read an SSH user CA key trusted by the host.
level: medium
lab: principal
---

You have a shell as the Principal deployment service account. Inspect its group membership and the SSH daemon's certificate-authentication configuration to determine whether the host trusts a certificate authority that the account can access.

**Access:** Existing OpenSSH session as svc-deploy.

~~~quiz
title: Principal Root Flag
kind: flag
prompt: |
  利用真实 SSH User CA 配置取得 root 证书登录，读取并提交 Root Flag。
answer: "TTP{r6n3q7v2m5c4p7x2}"
match: trim
~~~
