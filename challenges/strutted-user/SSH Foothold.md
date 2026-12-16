---
category: Linux Fundamentals
tags:
  - File Upload
  - Path Traversal
  - Credential Reuse
  - SSH
  - Credential Reuse
summary: 一台图片托管服务器即将交接，应用服务与主机账户的维护资料并不完整。
level: medium
lab: strutted
---

设计团队使用的图片托管服务即将交由新的维护人员接手。交接资料不完整，你需要确认应用服务与主机账户之间的访问边界。

~~~quiz
title: Tomcat 服务账户 Flag
kind: flag
prompt: |
  提交 Tomcat 服务账户可读取的完整 Web Flag。
answer: "TTP{h4n7k2m5q6r3s4vw}"
match: trim
hint: |
  从 Strutted 图片上传功能开始，确认服务端处理上传内容时的实际执行身份。
~~~

~~~quiz
title: 获取 james 账户的 User Flag
kind: flag
prompt: |
  提交 james 用户主目录中保存的完整 User Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
hint: |
  在取得 Web 阶段访问能力后，检查 Tomcat 实际使用的账户配置，并确认其中的凭据是否也被主机账户使用。
~~~
