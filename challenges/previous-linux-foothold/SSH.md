---
category: Linux Fundamentals
tags:
  - SSH
summary: A developer account is also used for maintaining the application host. Determine whether the information exposed by the site helps you reach that account.
level: medium
lab: previous
---

The PreviousJS service is maintained on a Linux host. Start from the assigned target's initial state, independently discover its exposed services and public application, then determine whether the application artifacts reveal a credential that is also valid for the host.

Submit the verification value belonging to the ordinary Linux account. The Challenge does not provide hostnames, port inventory or service details.

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  通过真实 SSH 登录取得普通 Linux 用户的完整 Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
~~~
