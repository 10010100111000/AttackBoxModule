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

**Access:** `http://<TARGET_IP>:80/`. If the application returns an absolute redirect to a hostname, inspect the `Location` header and resolve only the hostname actually observed.

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  提交通过下载功能读取到的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~
