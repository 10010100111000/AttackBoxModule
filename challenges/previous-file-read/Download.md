---
category: Web Security
tags:
  - Path Traversal
summary: The example service offers downloads for developers. Review how it handles the requested file.
level: medium
lab: previous
---

The PreviousJS documentation includes downloadable project examples. The service team expects the download feature to return only the requested example.

Review the download behavior and submit the file-reading verification value.

**Access:** HTTP on the target. Add the hostname previous.test to your hosts file, pointing it to the target IP.

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  提交通过下载功能读取到的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~
