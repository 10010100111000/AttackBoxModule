---
category: Web Security
tags:
  - DNS
  - Command Injection
summary: 运维人员使用网络诊断功能检查连通性，请评估输入处理与执行边界。
level: medium
lab: cronos
---

Cronos 的业务站点提供网络诊断功能。请从公开 Web 入口开始，独立完成必要的资产发现与利用，评估诊断功能的安全边界，最终取得服务运行账户权限。

**访问入口：** `http://<靶机 IP>:80/`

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
