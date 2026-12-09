---
category: Linux Privilege Escalation
tags:
  - Django SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: An integrated Linux target built around a community application and several connected host services. Review its security boundaries and retrieve each assessment checkpoint.
level: medium
lab: hacknet
---

This is the integrated HackNet challenge. Start at the public community application and assess the target's application and host-service boundaries. Each assessment milestone has its own Flag, and the complete exercise remains on a single target instance.

**Access:** `http://hacknet.trytopwn.test/`

Before browsing, add the target IP and hostname to the AttackBox `/etc/hosts` file:

```text
<TARGET_IP> hacknet.trytopwn.test
```

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag associated with the Web application assessment.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
~~~

~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
~~~

~~~quiz
title: Reach the web service identity
kind: flag
prompt: |
  Submit the complete Flag associated with the application service stage.
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
~~~

~~~quiz
title: Analyze the encrypted historical backups
kind: flag
prompt: |
  Submit the complete Flag associated with the historical-records assessment stage.
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
~~~

~~~quiz
title: Retrieve the system administrator's Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the system administrator stage.
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
~~~
