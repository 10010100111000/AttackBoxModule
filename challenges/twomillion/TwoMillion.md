---
category: Linux Privilege Escalation
tags:
  - Web 安全
  - Linux 基础
  - Linux 提权
summary: 两百万用户纪念活动重新开放注册。邀请码、账户设置与连接配置都交给了同一套 API。
level: easy
lab: twomillion
---

TwoMillion 的周年活动正在进行，平台邀请访客通过邀请码完成注册。登录后，用户可以访问旧版控制面板和连接配置页面。最近一次后台更新似乎没有经过完整验证，运维团队也留下了一些尚未处理的系统维护记录。

将 2million.trytopwn.test 解析到目标地址后开始调查。沿着 Web 应用、账户身份与主机权限之间的关系推进，最终取得目标系统的 root 权限。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  取得 Web 服务执行上下文后，提交应用配置中保存的 Web Flag。
answer: "TTP{m2w3b7q5n4c6v2kp}"
match: trim
hint: |
  从管理员 API 的行为入手，确认服务端如何处理账户权限更新与连接配置请求。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得本地 admin 用户的访问权限后，提交其主目录中的 User Flag。
answer: "TTP{m2u3s7r5q4n6c2kp}"
match: trim
hint: |
  检查 Web 应用配置中的数据库凭据，并验证它们是否在主机账户中重复使用。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成最后的本地权限提升后，提交 root 用户保存的 Root Flag。
answer: "TTP{m2r3t7x5p4q6n2kc}"
match: trim
hint: |
  阅读 admin 用户的本地邮件，检查当前 glibc 版本，并对照动态加载器的环境变量处理行为。
~~~
