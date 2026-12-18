---
category: Linux Privilege Escalation
tags:
  - Second-order SQL Injection
  - MariaDB FILE
  - File Write
  - Credential Reuse
  - su
summary: 资格赛开放注册和参赛者查询，请调查普通业务操作与主机权限的边界。
level: easy
lab: validation
---

# 场景

一个线上资格赛正在开放注册。访客填写用户名、选择国家后，可以查看相关参赛信息。

运营团队希望核对注册、参赛者查询及主机维护之间的访问范围。从正常业务开始探索，检查 Web 服务进程与主机身份之间的权限边界，并按阶段提交对应 Flag。

~~~quiz
title: Web service identity (User Flag)
kind: flag
prompt: |
  提交资格赛网站运行账户持有的完整 User Flag。
hint: 留意一次业务操作的结果会在哪些页面再次出现，并比较数据写入和后续读取时的行为。
answer: "TTP{22oalxy4necxtcu3}"
match: trim
~~~

~~~quiz
title: Native account authentication (Root Flag)
kind: flag
prompt: |
  验证应用凭据是否能够用于系统账户身份切换，取得 root 权限并提交 Root Flag。
hint: 检查应用配置中的认证信息是否只用于数据库；再验证这些凭据是否被复用于主机账户。注意区分 Web 进程身份与系统身份验证。
answer: "TTP{mp73puyk6wk5srzi}"
match: trim
~~~
