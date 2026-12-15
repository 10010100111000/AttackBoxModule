---
category: Linux Fundamentals
tags:
  - SSH
summary: 从 Web 服务中发现的线索，是否能帮助你取得这台 Linux 主机的普通用户访问权限？
level: medium
lab: health
---

# SSH Access

从公开的 Health Monitoring Tool 入口开始，完成内部 Gogs 数据访问与凭据恢复，再通过真实 SSH 服务取得普通 Linux 用户的访问权限。本题从全新靶机状态独立起步，不依赖 Web Challenge 的完成记录。

**访问入口：** `http://health.test/`，SSH 服务位于 TCP 22。

在 AttackBox 的 hosts 文件中添加目标映射：

```text
TARGET_IP health.test
```

将 `TARGET_IP` 替换为当前靶机实例的 IP。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  先完成 Webhook 重定向与内部 Gogs 用户搜索，再检查 API 返回的用户资料字段。
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  从 Gogs 返回的密码摘要和盐值恢复账户口令后，验证该凭据是否被 Linux SSH 账户复用；登录后确认身份并读取该用户的 Flag。
~~~
