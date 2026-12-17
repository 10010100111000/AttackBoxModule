---
category: Linux Privilege Escalation
tags:
  - SSH
summary: 部署主机的 SSH 证书信任边界需要完成最终安全审查。
level: medium
lab: principal
---

请从目标开始调查 Principal 员工门户中的身份与部署信息，再检查部署账户可访问的系统资源和 SSH 身份认证配置，判断其权限是否可能越过 root 权限边界。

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
  通过 SSH 验证部署账户的实际身份，并提交普通部署主机用户的完整 Flag。
answer: "TTP{p7m4k2r6v5c3x2n7}"
match: trim
hint: |
  取得管理员视图后，检查员工目录与安全设置之间的信息关联。留意某个看起来像应用配置密钥的值是否也被用于部署账户的系统认证。
~~~

~~~quiz
title: root 用户的 Flag
kind: flag
prompt: |
  取得 root 权限后，提交 root 用户持有的完整 Flag。
answer: "TTP{r6n3q7v2m5c4p7x2}"
match: trim
hint: |
  登录部署账户后，检查当前组成员身份及可读取的系统配置。关注 sshd 是否信任用户证书颁发机构，以及 CA 私钥的实际属主、组和读取权限。
~~~
