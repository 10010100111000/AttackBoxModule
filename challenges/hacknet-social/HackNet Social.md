---
category: Web Security
tags:
  - SSTI
summary: A community platform for security researchers invites you to review its public and member-facing workflows.
level: medium
lab: hacknet
---

HackNet Social is a small community for people who publish research notes, follow other practitioners and exchange messages. Review how the application handles user-generated content and member information, and determine whether the normal community workflows preserve the intended access boundaries.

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
