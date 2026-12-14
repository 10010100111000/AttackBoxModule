---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: 网站维护团队留下的部署资料比面向会员的文档更接近真实运行环境。
level: hard
lab: crossfit
---

IronPulse Performance Club 使用公开会员网站处理日常社区互动，并由维护团队管理主机账户和部署资料。请从靶机初始状态开始，自行侦察公开业务与对外服务，检查网站维护流程和账户资料之间的关系，取得普通系统账户访问权限。题面不预先提供服务清单、端口、FTP 或 SSH 入口。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~
