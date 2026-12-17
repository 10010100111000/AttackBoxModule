---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: 部署服务账户的主机访问权限需要完成季度复核。
level: medium
lab: principal
---

Principal 员工门户包含平台人员与服务账户的信息。请从目标开始调查员工门户中的身份与部署信息，检查管理员可见的信息是否足以访问部署主机，并通过 SSH 验证部署账户的实际身份。

~~~quiz
title: 身份安全审计记录
kind: flag
prompt: |
  完成身份认证与管理员访问边界检查，提交内部审计记录中的完整 Web Flag。
answer: "TTP{principal_jwe_plainjwt_admin_2026}"
match: trim
hint: |
  检查 HTTP 响应头和前端脚本，确认认证框架及其公开密钥端点。注意 JWE 加密解决的是机密性，不能单独证明内部身份声明经过可信签名验证。
~~~

~~~quiz
title: Principal User Flag
kind: flag
prompt: |
  提交普通部署主机用户阶段对应的完整 Flag。
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
hint: |
  取得管理员视图后，检查员工目录与安全设置之间的信息关联。留意某个看起来像应用配置密钥的值是否也被用于部署账户的系统认证。
~~~
