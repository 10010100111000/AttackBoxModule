---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
  - SSH
summary: An ordinary shell has been obtained on the host. Continue the assessment by examining the services and files available to that account.
level: medium
lab: hacknet
---

You have established an ordinary Linux foothold on the HackNet target. The host also runs the social-network application you assessed earlier. Continue the investigation from this account and determine whether the application's runtime data and local recovery material expose a path to full system access.

Use the same target instance; no second machine or replacement container is required.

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
