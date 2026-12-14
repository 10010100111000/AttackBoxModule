---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: 开发环境仍有一项尚未完成的主机维护审查。
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订服务、工程工作空间和定期维护任务运行在同一台主机上。请从靶机初始状态开始，自行侦察对外服务与业务入口，检查账户、可写工作区与系统维护流程之间的信任边界，完成整条主机权限审查。题面不预先提供域名、端口清单、SSH 服务信息或隐藏的开发环境入口。

如果 HTTP 服务返回重定向或页面链接指向其他主机名，请根据实际观察到的响应和业务内容识别主机名，再自行配置本地解析。不要使用第三方靶场的原始域名。

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  提交预订运营档案阶段的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  提交受保护工程资料阶段的完整 Flag。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 获取 Developer 账户的 Flag
kind: flag
prompt: |
  提交开发账户阶段的完整 User Flag。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~

~~~quiz
title: 获取目标系统 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Root Flag。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
