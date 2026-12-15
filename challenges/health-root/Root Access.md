---
category: Linux Privilege Escalation
tags:
  - Cron
summary: 一台主机上的 Web 任务会在后台持续运行。检查普通用户与系统维护任务之间的权限边界。
level: medium
lab: health
---

# Root Access

从全新靶机状态开始，依次完成 Web 内部服务访问、SSH 普通用户登录和 Root 阶段。检查普通用户可修改的数据与系统后台维护任务之间的信任边界，最终取得目标容器的 Linux Root 权限。本题不依赖其他 Challenge 的完成记录。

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
  从 Webhook Test 的 monitoredUrl 出站请求与 webhookUrl 回调两条方向入手，观察服务器如何处理重定向。
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  从 Gogs 返回的用户数据恢复凭据，验证 SSH 登录，并确认实际 Linux 用户身份。
~~~

~~~quiz
title: Retrieve the administrator's Flag
kind: flag
prompt: |
  提交目标容器 Root 阶段取得的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
hint: |
  检查 Root 每分钟执行的 Laravel scheduler，比较 Web 表单校验与后台任务读取数据库记录时的信任边界。
~~~
