---
category: Linux Privilege Escalation
tags:
  - SSH
  - Memory Corruption
  - Stack Overflow
  - SUID
summary: 内部报表组件未能正确限制消息索引，可能影响其执行权限边界。
level: hard
lab: overgraph
---

# System Integrity

OverGraph 的内部报表组件负责处理系统状态消息。请从公开公司网站开始，独立完成账户注册、管理控制台调查和媒体处理流程，再通过 SSH 检查内部报表服务的输入边界，验证能否取得目标系统最高权限。

**访问入口：** http://graph.trytopwn.test/

请将 `graph.trytopwn.test`、`internal.graph.trytopwn.test` 和 `internal-api.graph.trytopwn.test` 映射到靶机 IP。本题不依赖其他 Challenge 的完成记录或预先取得的 SSH 会话。最终目标是靶机容器内 root，不涉及 Worker 宿主机提权。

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
  检查媒体服务处理 HLS 播放列表的方式，关注 FFmpeg concat/subfile 协议与本地文件读取边界，再确认泄露内容能否用于 SSH 身份验证。
~~~

~~~quiz
title: System Integrity
kind: flag
prompt: |
  通过内部报表服务的输入处理缺陷取得目标容器内 root 权限，并提交 Root Flag。
answer: "TTP{r5z2b7n4t6c3m2qx}"
match: trim
hint: |
  SSH 登录后检查内部服务是否只监听回环地址。分析 Nreport 二进制的消息索引处理和状态数据布局，重点关注未校验的索引是否会覆盖函数指针或其他控制数据。
~~~
