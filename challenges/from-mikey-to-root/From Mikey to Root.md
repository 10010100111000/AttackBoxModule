---
category: Linux Privilege Escalation
tags:
  - SSTI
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
  Submit the complete Flag from the public Web application stage.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Inspect the profile editor and the likes view together; pay attention to how a member-controlled username is rendered.
~~~

~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag from the initial Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: Use the Mikey account details exposed by the Web stage to test the real SSH service, then confirm the resulting Linux identity.
~~~

~~~quiz
title: Reach the web service identity
kind: flag
prompt: |
  Submit the complete Flag from the web-service identity stage.
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
hint: Focus on the Web process identity and the local resources available to that service.
~~~

~~~quiz
title: Analyze the encrypted historical backups
kind: flag
prompt: |
  Submit the complete Flag from the historical backup review stage.
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
hint: Review how historical backups are protected and restored, including the role of encryption material.
~~~

~~~quiz
title: Retrieve the system administrator's Flag
kind: flag
prompt: |
  Submit the complete Flag from the target Linux Root stage.
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: Compare the encrypted SQL snapshots and inspect the new historical messages for a credential-reuse clue.
~~~
