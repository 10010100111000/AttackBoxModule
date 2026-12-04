---
category: Linux Privilege Escalation
tags:
  - Django SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: An integrated Linux target progresses from a Django social network through a service account and encrypted database archives to root.
level: medium
lab: hacknet
---

This is the integrated HackNet challenge. Start at the social-network application and follow the complete attack path through the initial Linux account, the web service identity, encrypted historical backups and root. Each major assessment milestone has its own Flag. The target remains a single instance throughout the challenge.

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
  Submit the User Flag belonging to the initial Linux account.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
~~~

~~~quiz
title: Reach the web service identity
kind: flag
prompt: |
  After obtaining execution as the web service identity, submit the checkpoint marker found in its private home directory.
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
~~~

~~~quiz
title: Analyze the encrypted historical backups
kind: flag
prompt: |
  Recover the archive marker from the incremental SQL backup after decrypting and comparing the snapshots.
answer: "TTP{aoj3hggcpgi4p5r6}"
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
