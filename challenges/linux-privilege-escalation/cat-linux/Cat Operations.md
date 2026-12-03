---
summary: Continue from the competition's recovered staff access and review the host's logging and internal project workflow.
level: medium
lab: cat
category: Linux Privilege Escalation
tags:
  - SSH
  - XSS
---

This assessment continues from the access recovered during the Cat Contest Web assessment. Review the host's ordinary staff operations, local records, and internal development workflow.

The internal source-control service and mail service are not exposed as public target ports. Use the access you have already established to investigate how those services are intended to be reached.

~~~quiz
title: Staff User Flag
kind: flag
prompt: |
  Retrieve and submit the complete User Flag from the competition host.
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Internal Review Root Flag
kind: flag
prompt: |
  Complete the internal project-review assessment and submit the complete Root Flag.
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
