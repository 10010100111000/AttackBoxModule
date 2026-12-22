---
category: Linux Fundamentals
tags:
  - Linux Basics
  - Credential Auditing
  - Credential Reuse
  - SSH
summary: Continue the service assessment and obtain a normal local account.
level: medium
lab: heal
---

# SSH Access

The resume service is only one part of the platform. Continue examining the data and configuration exposed by its connected services, then determine whether any recovered credentials are also trusted by the Linux host.

Obtain an SSH session as a normal user and recover the User Flag. This Challenge starts from a fresh instance, so reproduce the earlier Web path as needed.

~~~hint
id: heal-user-hint-1
title: Review the application data
content: The Rails application stores account records in its local database. Identify the password-hash format and audit the administrator's hash with a small wordlist.
~~~

~~~hint
id: heal-user-hint-2
title: Compare service credentials
content: The survey service has its own database configuration. Check whether the credentials used by that service are reused by a local account.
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
