---
category: Linux Fundamentals
tags:
  - IDOR
summary: 安全仪表板为运维人员保留网络快照，这些资料是否只对合适的身份开放？
level: medium
lab: cap
---

运维人员用一套网络安全仪表板查看连接状态并保存流量快照。请熟悉正常查看和下载流程，检查历史资料的可见范围是否符合账户职责。

完成普通系统用户阶段的验证，提交对应的 Flag。

```quiz
title: 网络快照服务器的普通用户
kind: flag
prompt: |
  请提交 Cap 主机上普通用户持有的完整 User Flag。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: 比较快照的业务归属与实际可访问范围。
```
