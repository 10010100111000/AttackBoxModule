---
category: Linux Privilege Escalation
tags:
  - SSH
  - Memory Corruption
  - SUID
summary: 内部报表组件未能正确限制消息索引，可能影响其执行权限边界。
level: hard
lab: overgraph
---

# System Integrity

OverGraph 的内部报表组件负责处理系统状态消息。调查员工工作流、媒体处理服务与本地报表组件之间的信任边界，再检查报表服务的输入处理是否可能影响目标系统的最高权限边界。最终目标是取得目标容器内的 root 权限，不涉及 Worker 宿主机。

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  独立完成账户注册，并提交新账户私有 Inbox 中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  从公开门户重新检查验证码验证逻辑，完成账户注册并确认私有 Inbox 的访问边界。
~~~

~~~quiz
title: Operations Review
kind: flag
prompt: |
  取得管理员控制台访问能力，提交私有 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
hint: |
  调查员工任务查询、消息投递、重定向与管理员浏览器的会话处理，确认如何取得动态管理员访问凭据。
~~~

~~~quiz
title: Media Processing
kind: flag
prompt: |
  通过媒体处理流程取得普通系统用户的 SSH 访问能力，并提交 User Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
hint: |
  检查媒体服务处理 HLS 播放列表的方式，关注播放列表引用外部资源时的文件访问边界，再确认泄露内容能否用于 SSH 身份验证。
~~~

~~~quiz
title: System Integrity
kind: flag
prompt: |
  通过内部报表服务的输入处理缺陷取得目标容器内 root 权限，并提交 Root Flag。
answer: "TTP{r5z2b7n4t6c3m2qx}"
match: trim
hint: |
  取得系统用户访问后，检查内部报表服务的监听范围与消息索引处理方式，留意异常索引是否会影响后续消息处理流程。
~~~
