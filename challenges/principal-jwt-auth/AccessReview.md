---
category: Web Security
tags:
  - JWT
summary: "季度复核开始了，员工门户中有哪些审计资料？"
level: medium
lab: principal
---

# 员工门户

Principal 正在进行季度权限复核。员工门户已经恢复使用，信息技术部门还在等这次复核的审计记录。

访问入口为 `http://<靶机IP>:8080/`。

~~~quiz
title: 身份审计
kind: flag
prompt: |
  提交员工门户身份审核记录中的完整 Flag。
answer: "TTP{principal_jwe_plainjwt_admin_2026}"
match: trim
~~~
