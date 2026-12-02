---
category: Web Security
tags:
  - File Upload
  - XSLT
summary: A document conversion service accepts scan results and transformation templates. Review its normal behavior and available project information to retrieve the Web Flag.
level: intermediate
lab: conversor
---

# Conversor Web

## Scenario

The infrastructure team uses an internal utility to turn network scan output into readable reports. The service allows registered users to upload scan results and a transformation template. The About page also provides project documentation.

## Task

Investigate the conversion service and obtain the Web-stage proof from the application host. Submit the Web Flag once you have demonstrated access at the web-service account boundary.

~~~quiz
title: Web Flag
kind: flag
prompt: |
  Retrieve the Web Flag from the application host after obtaining code execution through the service's intended document-processing workflow.
answer: "TTP{ef206296a8fd21a8}"
match: trim
hint: Review the project files and deployment notes, then compare how uploaded documents are stored and processed.
~~~
