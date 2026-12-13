---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Path Traversal
  - SSH
  - Sudo
summary: "开发者关心示例能否正常运行，项目团队还要保证文档站持续可用。"
level: medium
lab: previous
---

# 项目运营

PreviousJS 是一个 JavaScript 框架。首页向访客介绍项目，开发者登录后可以查阅文档、下载配套示例。

~~~quiz
title: 开发文档
kind: flag
prompt: |
  提交开发文档页面上显示的完整 Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
~~~

~~~quiz
title: 示例下载服务的标记文件
kind: flag
prompt: |
  提交示例下载服务的标记文件中保存的完整 Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
~~~
