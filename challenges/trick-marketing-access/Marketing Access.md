---
summary: 市场团队启用了一套新的资料门户，旧业务系统中保存的配置和文件访问规则可能仍然影响它。
level: medium
category: Web Security
tags:
  - DNS
  - Virtual Hosting
  - SQL Injection
  - MariaDB FILE
  - Path Traversal
  - Local File Inclusion
  - SSH
lab: trick
---

市场团队最近上线了一套内部资料门户。负责维护的同事希望确认文件访问功能没有越过业务边界，但交接资料并不完整。

你拿到目标地址后，发现公开站点看起来只是企业的普通业务页面。至于其他服务是否也在同一台主机上，就得自己弄清楚了。

**访问入口：** `http://<靶机 IP>:80/`。

~~~quiz
title: Payroll 数据库 Flag
kind: flag
prompt: |
  提交 Payroll 业务数据库中取得的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: |
  从公开站点和 DNS 服务开始，调查业务应用的登录与数据查询行为。
~~~

~~~quiz
title: File Disclosure Flag
kind: flag
prompt: |
  提交受限运营审计材料中保存的完整 Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: |
  检查数据库服务账户的文件读取能力，留意它能够访问哪些 Web 服务配置和业务文件。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  取得主机普通用户访问后，提交其主目录中保存的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: |
  通过数据库读取到的 Web 服务配置，发现其他站点后再检查其文件加载参数与服务端执行身份。
~~~
