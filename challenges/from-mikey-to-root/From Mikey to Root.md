---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Insecure Deserialization
  - Password Cracking
  - Credential Reuse
  - SSH
summary: An online research community and its host services share application data, credentials and historical records.
level: medium
lab: hacknet
---

HackNet Social stores member profiles, posts and private information. Its host also runs services that process application cache data and historical backups. Assess the target from its initial state, trace the trust boundaries between the community application and host services, and obtain root access to the target system.

~~~quiz
title: Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag obtained from the community application's member-information workflow.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Inspect the profile editor and the likes view together; pay attention to how a member-controlled username is rendered.
~~~

~~~quiz
title: Mikey's Linux user Flag
kind: flag
prompt: |
  Submit the complete Flag read after obtaining Mikey's Linux account.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: Use the Mikey account details exposed by the Web stage to test the real SSH service, then confirm the resulting Linux identity.
~~~

~~~quiz
title: Sandy's service identity Flag
kind: flag
prompt: |
  Submit the complete Flag obtained after reaching the Linux identity that runs the Web application.
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
hint: Inspect the application's cache backend and the permissions of its cache directory. Determine which Linux account processes cached objects.
~~~

~~~quiz
title: Historical backup review Flag
kind: flag
prompt: |
  Submit the complete Flag recovered from the encrypted historical backup records.
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
hint: Compare the encrypted backups and examine how the private-key material is protected; use the snapshots to identify records added after the baseline.
~~~

~~~quiz
title: Root user's Flag
kind: flag
prompt: |
  Submit the complete Flag read as the root user on the target system.
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: Compare successive decrypted snapshots and inspect the newly added messages for credentials that may be valid on another service.
~~~
