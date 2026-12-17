---
category: Linux Privilege Escalation
tags:
  - Web Cache Poisoning
  - XSS
  - HTTP Request Smuggling
  - SSRF
  - Path Traversal
  - SSH
  - Command Injection
summary: "Caption Networks 的业务系统依赖多项后台服务。请从平台提供的目标开始进行独立安全评估，最终取得目标系统的 root 权限。"
level: hard
lab: caption
---

Caption Networks 的业务平台由多个相互协作的组件组成。请从平台提供的目标开始，独立完成安全评估并取得目标系统的 root 权限。

~~~quiz
title: 获取主管审计记录中的 Web Flag
kind: flag
prompt: |
  提交通过门户与主管审计流程取得的完整 Web Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
hint: |
  检查防火墙清单的请求头处理与共享缓存行为，关注主管浏览器访问该页面时发生的变化。
~~~

~~~quiz
title: 确认代理升级协议
kind: question
prompt: |
  用于将 HTTP/1.1 连接升级为明文 HTTP/2 的协议名称是什么？
answer: "h2c"
match: trim
hint: |
  检查边缘代理对 Upgrade 请求的处理，以及后续请求是否仍受原有路径 ACL 约束。
~~~

~~~quiz
title: 获取内部 SSH 日志中的 Proxy Flag
kind: flag
prompt: |
  提交内部 SSH 身份验证日志中保存的完整 Proxy Flag。
answer: "TTP{r7p3d6k2x5m7c4va}"
match: trim
hint: |
  通过受保护的日志与下载功能检查内部文件服务，留意 SSH 身份验证日志中的审计记录。
~~~

~~~quiz
title: 获取运维账户的 User Flag
kind: flag
prompt: |
  提交通过内部文件服务取得 SSH 凭据后，在运维账户个人目录中读取的完整 User Flag。
answer: "TTP{h5n2w7c4p6x3m7kd}"
match: trim
hint: |
  从内部文件服务恢复 SSH 身份验证材料，登录后确认当前 Linux 用户并检查其个人目录。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  提交以 root 身份读取的完整 Root Flag。
answer: "TTP{q3v6b2m7r5x7c4nd}"
match: trim
hint: |
  检查本机后台进程的运行身份，以及外部输入是否会影响高权限进程执行的操作。
~~~
