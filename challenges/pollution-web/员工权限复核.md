---
category: Web Security
level: hard
lab: pollution
summary: Collect 正在复核员工账户与内部服务权限。请从公开业务入口调查异常访问，并确认相关审计记录是否受到影响。
tags:
  - XXE
  - Business Logic
  - Password Cracking
---

# 员工权限复核

Collect 收到一份有关账户权限异常的反馈。请从公开业务入口开展调查，确认普通账户能否触及受保护的业务记录。

**访问入口：** `http://<靶机 IP>:80/`

~~~quiz
title: 权限审查记录
kind: flag
prompt: |
  从公开业务入口完成员工权限复核，提交本次调查中取得的完整审计 Flag。
answer: "TTP{p3w7x2m5n6q4r7vy}"
match: trim
hint: |
  留意员工讨论区中与 API 管理有关的主题和附件，确认其中是否包含可用于权限变更的请求记录。随后检查 XML 集成功能对外部资源的处理方式，以及不同应用如何验证共享会话。
~~~
