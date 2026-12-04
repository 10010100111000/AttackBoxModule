---
category: Web Security
tags:
  - SSTI
summary: A community platform for security researchers invites you to review the activity behind its public posts.
level: medium
lab: hacknet
---

HackNet Social is a small community for people who publish research notes, follow other practitioners and exchange messages. Assess whether member records remain private when the application renders the people who liked a post. Recover the hidden Web assessment marker, then use the exposed account data to reach the initial Linux account.

**Access:** `http://hacknet.trytopwn.test/`

Before browsing, add the target IP and hostname to the AttackBox `/etc/hosts` file:

```text
<TARGET_IP> hacknet.trytopwn.test
```

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the marker recovered from the private member record exposed by the likes view.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
~~~

~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Use the discovered account details to access the initial Linux user and submit its User Flag.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
~~~
