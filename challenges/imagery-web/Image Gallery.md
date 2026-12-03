---
category: Web Security
tags:
  - XSS
  - Path Traversal
  - Command Injection
summary: Investigate an image gallery's report review, administrative logs and image-processing workflow to reach a local account.
level: medium
lab: imagery
---

# Image Gallery

A small image-hosting service lets members upload pictures, organize collections and report problems. Its administration team reviews incoming reports and maintains activity logs.

**Connection:** Add the target IP and the hostname `imagery.lab` to your local hosts file, then visit `http://imagery.lab:8000`. The same hostname is used for SSH after you discover a valid account.

**Objective:** Start with the public website, investigate the application's trust boundaries and obtain the User Flag from a normal local account. The target includes ordinary registration, image upload, gallery management and image transformations; do not assume every visible feature is an exploit.

~~~quiz
title: User Flag
kind: flag
prompt: |
  Complete the Web-to-local-user path and submit the exact User Flag.
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~
