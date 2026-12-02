---
category: Linux Fundamentals
tags:
  - SQLite
  - SSH
summary: Continue from the web-service foothold, inspect application data and establish a normal SSH login as the local user.
level: intermediate
lab: conversor
---

# Conversor Access

## Scenario

You have established a low-privilege foothold on the conversion server. The application stores user and report information locally. A separate SSH service is exposed for system administration.

## Task

Inspect the application data, recover the local account credential, and use the available SSH service to establish a user session. Submit the User Flag from the account's home directory.

~~~quiz
title: User Flag
kind: flag
prompt: |
  Establish SSH access as the local application operator and submit the User Flag.
answer: "TTP{b42f6c419840cb18}"
match: trim
hint: Review the database schema, identify how passwords are stored, and check whether application credentials are reused by a local account.
~~~
