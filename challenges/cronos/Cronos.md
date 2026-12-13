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
title: Cronos 的域名记录
kind: flag
prompt: |
  请提交 Cronos 域名记录中包含的完整 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 检查正向或反向区域中的信息公开范围。
~~~

~~~quiz
title: 管理后台的业务资料
kind: flag
prompt: |
  请提交 Cronos 管理后台业务资料中的完整 Web Authentication Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 观察登录流程的真实数据库行为。
~~~

~~~quiz
title: 网络诊断服务的运行账户
kind: flag
prompt: |
  请提交运行 Cronos 网络诊断功能的服务账户持有的完整 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 分析已登录页面的正常网络诊断请求。
~~~

~~~quiz
title: Cronos 主机管理员
kind: flag
prompt: |
  请提交 Cronos 服务器的系统管理员持有的完整 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 从低权限账户开始查看定时执行的程序及文件所有者。
~~~
