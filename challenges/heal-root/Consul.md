---
category: Linux Privilege Escalation
tags:
  - Linux Basics
  - Linux Privilege Escalation
  - Consul
  - Service Misconfiguration
summary: Review a local service running with elevated privileges and complete the assessment.
level: medium
lab: heal
---

# Consul

A normal account is not the end of the assessment. Review the services listening on loopback and the permissions under which they operate. Determine whether a local user can influence a privileged service through its management interface.

This Challenge starts from a fresh instance. Reproduce the Web and User stages before completing the final objective and recovering the Root Flag.

~~~hint
id: heal-root-hint-1
title: Look beyond exposed ports
content: Enumerate local listeners and inspect the configuration of services that are not reachable directly from the network.
~~~

~~~hint
id: heal-root-hint-2
title: Review service checks
content: Pay attention to the Consul agent configuration, its script-check policy, and the operating-system identity used to run checks.
~~~

~~~quiz
title: Web Flag
kind: flag
prompt: |
  Submit the Web Flag recovered from the earlier application stage.
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  Submit the User Flag from the normal Linux account.
answer: "TTP{c4n7p2w5r6x3m7qa}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  Submit the Root Flag from the target system.
answer: "TTP{z6h3k5m2v7q4p6bc}"
match: trim
~~~
