---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Cron
summary: Continue from the image service foothold, recover the local account and investigate the privileged backup utility's scheduled-job management.
level: medium
lab: imagery
---

# Charcol Backup Suite

The image service is only one part of this host. A local account has access to a custom backup utility that manages encrypted archives and scheduled jobs.

**Connection:** Add the target IP and the hostname `imagery.lab` to your local hosts file. Start at `http://imagery.lab:8000`; the SSH service uses the same hostname.

**Objective:** Reproduce the initial Web path, recover the normal local account, then investigate the utility's password-reset and automated-job features. Obtain both Flags through the intended account and privilege boundaries.

~~~quiz
title: User Flag
kind: flag
prompt: |
  Recover the normal local account and submit its exact User Flag.
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  From the normal local account, cross the privileged backup and scheduled-job boundary and submit the exact Root Flag.
answer: "TTP{fnucmoxulklmboxa}"
match: trim
~~~
