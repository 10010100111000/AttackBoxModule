---
category: Linux Privilege Escalation
tags:
  - SSH
summary: The platform's deployment access still needs its final security review.
level: medium
lab: principal
---

Start from the assigned target's initial state and independently discover the public employee portal and exposed services. Follow the actual application and credential path to obtain ordinary deployment-host access, then review the SSH Certificate Authority trust boundary and determine whether the resulting privileges are appropriately constrained. The Challenge does not provide hostnames, port inventory, SSH details, credentials or an existing shell.

~~~quiz
title: Principal Root Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the system administrator stage.
answer: "TTP{r6n3q7v2m5c4p7x2}"
match: trim
~~~
