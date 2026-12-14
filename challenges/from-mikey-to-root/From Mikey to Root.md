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

Start from the assigned target's initial state and independently discover its exposed services and application entry points. Follow any HTTP redirect returned by the target and resolve only hostnames discovered from actual responses. The Challenge does not pre-disclose a hostname or service inventory.

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag from the public Web application stage.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how the application handles member-provided content.
~~~

~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag from the initial Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After establishing application access, examine the relationship between account records and normal host identities.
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
  Submit the complete Flag from the system administrator stage.
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: Finish by examining the trust boundaries around privileged services and their configuration.
~~~
