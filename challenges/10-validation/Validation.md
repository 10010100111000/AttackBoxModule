---
category: Linux Privilege Escalation
tags:
  - Second-order SQL Injection
  - MariaDB FILE
  - File Write
  - Credential Reuse
  - SSH
  - su
summary: 资格赛开放注册和参赛者查询，请调查普通业务操作与主机权限的边界。
level: medium
lab: validation
---

# 场景

一个线上资格赛正在开放注册。访客填写用户名、选择国家后，可以查看相关参赛信息。

运营团队希望核对注册、参赛者查询及主机维护之间的访问范围。从正常业务开始探索，分别提交 Web 运行账户和 Root 对应的 Flag。

**访问入口：** `http://<靶机 IP>:80/`。主机 SSH 服务开放在 TCP 22。

```quiz
title: Web foothold (User Flag)
kind: flag
prompt: |
  提交资格赛网站运行账户持有的完整 User Flag。
hint: 留意一次业务操作的结果会在哪些页面再次出现，并比较数据写入和后续读取时的行为。
answer: "TTP{22oalxy4necxtcu3}"
match: trim
```

```quiz
title: Native authentication (Root Flag)
kind: flag
prompt: |
  通过主机原生身份验证取得 Root 权限，并提交 Root Flag。
hint: 检查应用配置中的认证信息是否只用于数据库；再验证这些凭据是否被复用于主机账户。注意区分 Web 进程身份与系统身份验证。
answer: "TTP{mp73puyk6wk5srzi}"
match: trim
```
