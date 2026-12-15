---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: 部署服务账户的主机访问权限需要完成季度复核。
level: medium
lab: principal
---

Principal 员工门户包含平台人员与服务账户的信息。请从公开门户重新完成身份审查，检查管理员可见的信息是否足以访问部署主机，并通过 SSH 验证部署账户的实际身份。本题从全新靶机开始，不依赖 Web Challenge 的完成记录或已有会话。

**Access:** `http://<靶机IP>:8080/` (HTTP/8080); SSH is available on TCP/22 after the application investigation.

~~~quiz
title: Principal User Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary deployment-host user stage.
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
hint: |
  取得管理员视图后，检查员工目录与安全设置之间的信息关联。留意某个看起来像应用配置密钥的值是否也被用于部署账户的系统认证。
~~~
