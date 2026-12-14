---
category: Web Security
tags:
  - Virtual Host
  - Auth
  - CMS
  - Code Injection
  - RCE
summary: 一家网络安全公司的宣传网站看起来相当普通；问题可能不在它展示出来的那一面。
level: easy
lab: boardlight
---

# BoardLight Web

BoardLight 负责企业的安全咨询、监测与日常防护。它的官方网站提供服务介绍和咨询渠道。请从这家公司对外开放的 Web 服务入手，调查应用与管理功能之间的安全边界。

**起点：** `http://<靶机IP>:80/`。这是本题提供的唯一初始入口。请先浏览公开网站，从页面中自行识别基础域名；实验环境不提供公共 DNS 解析，需要时再将发现的域名映射到当前靶机 IP。后续发现的内部业务域名也需要自行添加对应解析。请只在授权靶场范围内进行操作。

目标是发现并访问隐藏的 CRM 虚拟主机，完成真实 Dolibarr 管理功能的安全评估，最终获得 Web 服务账户可访问的 Flag。

~~~quiz
title: 识别隐藏 CRM 虚拟主机
kind: question
prompt: |
  通过 HTTP Virtual Host 枚举发现的 CRM 完整主机名是什么？提交完整主机名。
answer: "crm.boardlight.trytopwn.test"
match: ignore-case
hint: |
  先从公开网站的联系信息确认基础域名，再对同一个目标 IP 发送不同的 HTTP Host 值并比较响应。注意：DNS 解析成功不等于对应的虚拟主机真实存在。
~~~

~~~quiz
title: 取得 Web 服务账户的 Flag
kind: flag
prompt: |
  取得 Web 服务端代码执行能力后，读取 Web 服务账户权限范围内的 Flag，并提交完整内容。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
~~~
