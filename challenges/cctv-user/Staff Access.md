---
category: Linux Privilege Escalation
level: medium
lab: cctv
summary: SecureVision's monitoring service exchanges maintenance information with an internal workstation. Reconstruct the operator's access and retrieve the account's protected file.
tags:
  - PCAP Analysis
  - Password Cracking
  - Credential Reuse
---

SecureVision's staff are moving to a new monitoring platform, but an older maintenance workstation remains in service. Review the monitoring environment and determine which staff account still has access to the workstation.

The public site is hosted at \`cctv.ttp\`; use that hostname when opening the service.

~~~quiz
title: Maintenance protocol identity
kind: question
prompt: Which account name authenticates to the internal maintenance service?
answer: "sa_mark"
hint: The backup log records successful operations, but not every detail of the exchange that produced them.
match: trim
~~~

~~~quiz
title: Staff account file
kind: flag
prompt: Submit the User Flag from the SecureVision staff account.
answer: "TTP{cctv_sa_mark_user_39a7b5c1}"
hint: The employee notice in the account's home directory provides context for the system migration.
match: trim
~~~
