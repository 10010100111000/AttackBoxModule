---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: The host delegates an infrastructure-management task to Terraform. Audit the trust boundary before running it as root.
level: medium
lab: previous
---

You have obtained access to the ordinary Linux account. The host allows that account to run a restricted Terraform command with elevated privileges.

Review the sudo permission, Terraform CLI configuration and provider loading behavior. Obtain the final verification value from the administrator's protected file.

**Access:** SSH on the target. Add the hostname `previous.test` to your hosts file, pointing it to the target IP.

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用 Terraform 的权限边界获得 Root 权限，并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
