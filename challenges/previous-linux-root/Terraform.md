---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: The host delegates a narrow infrastructure-management task to its developer account. Audit the boundary before trusting it.
level: medium
lab: previous
---

You have obtained access to the ordinary Linux account. The host also contains an infrastructure-as-code workflow used to publish application examples.

Review the account's permitted administrative operation and retrieve the final verification value.

**Access:** SSH on the target. Add the hostname previous.test to your hosts file, pointing it to the target IP.

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  突破主机的本地权限边界，并提交系统管理员持有的完整 Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
