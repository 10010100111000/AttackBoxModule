---
category: Web Security
tags:
  - File Upload
summary: PermX 的在线学习门户使用了一个真实的文件上传组件，应用配置也连接着本机服务账户。
level: easy
lab: permx
---

PermX 提供公开的在线学习门户和课程信息。请从公开网站开始，识别实际运行的学习管理系统，检查它的文件处理流程，并追踪应用配置与主机账户之间的关系。

完成从 Web 入口到普通 Linux 用户的路径，提交 User Flag。

**访问入口：** http://<靶机IP>/

~~~quiz
title: 获取 PermX User Flag
kind: flag
prompt: |
  提交通过 Web 入口和后续身份验证路径取得的完整 User Flag。
answer: "TTP{ch4m1l0_c0nf1g_g1v35_ssh}"
match: trim
~~~
