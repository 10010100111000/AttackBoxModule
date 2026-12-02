---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Python
summary: Audit the local user's permitted administrative command and the environment inherited by privileged process inspection.
level: hard
lab: conversor
---

# Conversor Root

## Scenario

You have a working SSH session on the conversion server. The account has a narrowly scoped passwordless administrative permission. Review the command's version, behavior and interaction with running processes.

## Task

Cross the local privilege boundary and retrieve the Root Flag.

~~~quiz
title: Root Flag
kind: flag
prompt: |
  Obtain effective root access on the Conversor host and submit the Root Flag.
answer: "TTP{8d8797710e68529e}"
match: trim
hint: Inspect the permitted command, its version and how it discovers runtimes belonging to other processes.
~~~
