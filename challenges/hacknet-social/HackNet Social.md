---
category: Web Security
tags:
  - SSTI
summary: A community platform for security researchers invites you to review the activity behind its public posts.
level: medium
lab: hacknet
---

HackNet Social is a small community for people who publish research notes, follow other practitioners and exchange messages. Create an account and explore the site as an ordinary member. The team wants an assessment of whether profile data remains private when it is displayed in community activity.

**Access:** `http://hacknet.trytopwn.test/`

Before browsing, add the target IP and hostname to the AttackBox `/etc/hosts` file:

```text
<TARGET_IP> hacknet.trytopwn.test
```

Obtain the Flag belonging to the ordinary system account reached through your assessment.

~~~quiz
title: Retrieve the ordinary account's Flag
kind: flag
prompt: |
  Submit the complete User Flag obtained from the target.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
~~~
