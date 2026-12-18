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

HackNet Social is a community for people who publish research notes, follow other practitioners and exchange messages. Assess how the application handles user-generated content and member information, then use what you learn to obtain an initial Linux user foothold on the target.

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
