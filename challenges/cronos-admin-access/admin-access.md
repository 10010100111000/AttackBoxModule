---
category: Web Security
tags:
  - DNS
  - SQLi
summary: Cronos 的业务站点包含身份验证功能，请评估其访问控制是否可靠。
level: medium
lab: cronos
---

Cronos 提供面向用户的业务站点。请从公开 Web 入口开始，独立完成必要的资产发现与身份验证测试，最终取得后台业务数据。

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
