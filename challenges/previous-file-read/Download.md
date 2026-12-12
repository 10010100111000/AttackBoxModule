---
category: Web Security
tags:
  - Path Traversal
summary: 检查 PreviousJS 的示例下载服务可以提供哪些文件。
level: medium
lab: previous
---

PreviousJS 为开发人员提供示例项目下载。请评估下载功能的文件访问范围，提交下载服务的 Flag。

**访问说明**　请在 hosts 文件中将 previous.test 映射到目标 IP，通过 HTTP 访问。

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  提交通过下载功能读取到的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~
