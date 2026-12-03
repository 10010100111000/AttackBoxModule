---
category: Linux Privilege Escalation
tags:
  - Django SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: An integrated Linux target begins as a Django social network and progresses from a web foothold through a service account to root.
level: medium
lab: hacknet
---

This is the integrated HackNet challenge. Start at the social-network application, establish the initial Linux foothold, and continue through the target's local services and recovery data until you obtain root access.

**Access:** `http://hacknet.trytopwn.test/`

Before browsing, add the target IP and hostname to the AttackBox `/etc/hosts` file:

```text
<TARGET_IP> hacknet.trytopwn.test
```

The target uses one instance throughout the challenge. The Web Security exercise uses the same image for a focused first-stage assessment; this integrated exercise includes both the User and Root Flag stages.

~~~quiz
title: Retrieve the ordinary Linux user's Flag
kind: flag
prompt: |
  Submit the complete User Flag belonging to the initial Linux account.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
~~~

~~~quiz
title: Retrieve the system administrator's Flag
kind: flag
prompt: |
  Complete the privilege-escalation path and submit the complete Root Flag.
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
~~~
