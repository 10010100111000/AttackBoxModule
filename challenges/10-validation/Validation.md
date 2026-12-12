---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Credential Reuse
summary: 核对资格赛报名系统中的参赛者资料和主机账户权限。
level: medium
lab: validation
---

# 场景

一个线上资格赛正在开放注册。访客填写用户名、选择国家后，可以查看相关参赛信息。

运营团队希望核对注册、参赛者查询及主机维护之间的访问范围。从正常业务开始探索，分别提交网站运行账户和系统管理员对应的 Flag。

```quiz
title: Web foothold (User Flag)
kind: flag
prompt: |
  提交资格赛网站运行账户持有的完整 User Flag。
answer: "TTP{22oalxy4necxtcu3}"
match: trim
hint: 留意一次业务操作的结果会在哪些页面再次出现。
```


```quiz
title: Native authentication (Root Flag)
kind: flag
prompt: |
  提交资格赛主机系统管理员持有的完整 Root Flag。
answer: "TTP{mp73puyk6wk5srzi}"
match: trim
hint: 比较应用维护与系统账户之间的权限边界。
```
