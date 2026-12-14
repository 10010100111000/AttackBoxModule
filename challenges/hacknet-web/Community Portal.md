---
category: Web Security
tags:
  - SSTI
summary: Community workflows expose a trust-boundary issue in how member information is rendered.
level: medium
lab: hacknet
---

HackNet Social is a community for people who publish research notes, follow other practitioners and exchange messages. Review the public and member-facing workflows, focusing on how the application handles user-generated content and member information. This Challenge ends at the Web application assessment.

**Initial entry:** `http://<TARGET_IP>:80/`. Inspect the HTTP response and follow the application's redirect if one is returned. Resolve any hostname discovered from that response yourself; the Challenge does not pre-disclose it.

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag associated with the Web application assessment.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~
