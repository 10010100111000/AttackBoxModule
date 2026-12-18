---
category: Linux Privilege Escalation
tags:
  - DNS
  - SQLi
  - Command Injection
  - Cron
summary: Cronos 是一台提供网络业务的 Linux 主机，本次评估需要确认其应用与系统权限边界。
level: medium
lab: cronos
---

Cronos 是一台用于提供网络业务的 Linux 主机。请从目标初始状态开始，自行发现可访问的攻击面并完成安全评估，最终取得目标系统 root 权限。

~~~quiz
title: 网络资产记录的访问标记
kind: flag
prompt: |
  请提交目标 DNS 区域中保存的完整 Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: |
  识别目标权威区域，确认是否能读取未公开的记录。
~~~

~~~quiz
title: 业务账户的访问标记
kind: flag
prompt: |
  请提交通过业务身份验证后取得的完整 Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: |
  观察登录流程在不同输入下的真实响应。
~~~

~~~quiz
title: 服务运行账户的访问标记
kind: flag
prompt: |
  请提交网络诊断服务运行账户能够读取的完整 Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: |
  比较正常诊断请求与实际处理结果，确认服务端执行上下文。
~~~

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标系统最高权限下取得的完整 Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: |
  从系统任务的执行身份和被执行文件的写入权限之间寻找边界。
~~~
