---
category: Linux Privilege Escalation
tags:
  - DNS
  - Cron
summary: Cronos 的业务站点、后台管理和定期维护共用一套基础设施。
level: medium
lab: cronos
---

Cronos 准备梳理对外业务和内部管理职责。请从分配的目标主机开始，评估业务资产、后台认证、应用运行权限与系统维护权限。

四项结果可以分别提交。

~~~quiz
title: DNS Discovery
kind: flag
prompt: |
  使用目标提供的真实 DNS 服务完成信息收集，提交 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 检查正向或反向区域中的信息公开范围。
~~~

~~~quiz
title: Web Authentication
kind: flag
prompt: |
  调查发现的 Web 应用的身份验证边界，获取业务系统内的 Web Authentication Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 观察登录流程的真实数据库行为。
~~~

~~~quiz
title: Web Execution
kind: flag
prompt: |
  在目标服务账户权限下完成进一步验证，获取 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 分析已登录页面的正常网络诊断请求。
~~~

~~~quiz
title: Root
kind: flag
prompt: |
  检查本机任务与文件权限，获得容器内 root 权限并提交 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 从低权限账户开始查看定时执行的程序及文件所有者。
~~~
