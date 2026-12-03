---
category: Linux Privilege Escalation
tags:
  - Cron
summary: 一台主机上的 Web 任务会在后台持续运行。检查普通用户与系统维护任务之间的权限边界。
level: medium
lab: health
---

# Root Access

你已取得普通 Linux 用户的访问权限。继续检查主机上的后台维护流程，突破最后的本地权限边界并取得管理员级访问权限。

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

~~~quiz
title: Retrieve the administrator's Flag
kind: flag
prompt: |
  提交管理员对应的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
~~~
