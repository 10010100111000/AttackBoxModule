---
category: Web Security
tags:
  - SSTI
summary: Community workflows expose a trust-boundary issue in how member information is rendered.
level: medium
lab: hacknet
---

HackNet Social is a community for people who publish research notes, follow other practitioners and exchange messages. Review the public and member-facing workflows, focusing on how the application handles user-generated content and member information. This Challenge ends at the Web application assessment.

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
