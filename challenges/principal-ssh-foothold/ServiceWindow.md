---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: The deployment service account still needs its quarterly access review.
level: medium
lab: principal
---

The Principal employee portal contains information about the people and services that keep the platform running. Start from the public portal and repeat the required identity assessment. Determine whether the information exposed to an administrator is sufficient to access the deployment host. This Challenge uses a fresh target and does not depend on the Web Challenge's completion record or an existing session.

**Access:** `http://<靶机IP>:8080/` (HTTP/8080); SSH is available on TCP/22 after the application investigation.

~~~quiz
title: Principal User Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary deployment-host user stage.
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
hint: |
  取得管理员视图后，检查员工目录与安全设置之间的信息关联。留意某个看起来像应用配置密钥的值是否也被用于部署账户的系统认证。
~~~
