---
summary: "仪表板上的连接记录来自一台持续运行的监控主机。"
level: hard
lab: cap
---

# 监控主机

值班人员在 Cap 的仪表板上查看网络连接。需要保留现场记录时，他们可以保存一份流量快照，稍后再下载。

```quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: 留意业务记录中的账户信息与不同服务身份之间的关系。
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: 比较程序实际获得的权限与当前账户的日常职责。
```
