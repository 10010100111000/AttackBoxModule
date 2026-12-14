---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: The host delegates an infrastructure-management task to Terraform. Audit the trust boundary before running it as root.
level: medium
lab: previous
---

Start from the assigned target's initial state and independently discover the services and application path needed to obtain ordinary Linux user access. Then review the sudo permission, Terraform CLI configuration and provider loading behavior. Obtain the final verification value from the administrator's protected file. The Challenge does not provide hostnames, port inventory, SSH details or service credentials.

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用 Terraform 的权限边界获得 Root 权限，并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
