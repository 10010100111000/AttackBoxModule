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

Start from the assigned target's initial state. Discover the exposed services and follow the HTTP response to identify the community portal; the Challenge does not provide a hostname, port inventory or service list.

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag associated with the Web application assessment.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~
~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After understanding the application data, follow how that identity relates to the host's ordinary account access.
~~~


