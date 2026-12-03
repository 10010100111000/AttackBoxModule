---
category: Linux Fundamentals
tags:
  - SSH
summary: 从 Web 服务中发现的线索，是否能帮助你取得这台 Linux 主机的普通用户访问权限？
level: medium
lab: health
---

# SSH Access

你已经掌握 Health Monitoring Tool 的公开入口。继续调查主机上运行的服务与账户之间的关系，取得普通 Linux 用户的访问权限。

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
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
~~~
