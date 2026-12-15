---
category: Linux Fundamentals
tags:
  - SSTI
  - Credential Reuse
  - SSH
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
hint: Inspect the profile editor and the likes view together; pay attention to how a member-controlled username is rendered.
~~~
~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: Use the Mikey account details exposed by the Web stage to test the real SSH service, then confirm the resulting Linux identity.
~~~


