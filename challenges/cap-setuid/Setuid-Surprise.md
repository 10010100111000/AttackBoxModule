---
summary: 综合复习网络快照 IDOR 与凭据复用，并利用 Python 文件 capability 完成权限边界突破。
level: hard
lab: cap
---

# 场景

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。你需要从公开网络安全仪表板开始，对整台主机进行完整安全评估，追踪从 Web 数据泄露到本地权限边界的整个过程。

**访问入口：** `http://<靶机IP>:80/`。FTP/21 和 SSH/22 是后续可枚举的网络服务，不需要预先配置 hosts。

# 任务

完成从 Web 快照访问到系统最高权限的完整利用链，提交用户 Flag 和 Root Flag。

本题包含 User 与 Root 两个连续阶段；两个阶段都在同一台新实例中完成，不依赖 `Packet Drop` Challenge 的完成状态。

```quiz
title: Root of Trust — User
kind: flag
prompt: |
  从网络快照 IDOR 开始，恢复 FTP 凭据并取得 Nathan 的用户级访问，提交 user Flag。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: 留意业务记录中的账户信息与不同服务身份之间的关系。
```

```quiz
title: Root of Trust — Root
kind: flag
prompt: |
  在取得 Nathan 的访问权限后，检查系统文件 capability，利用实际配置的 Python capability 完成权限提升并提交 root Flag。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: 检查常见可执行文件的 file capabilities，留意是否有程序被授予改变进程 UID 的能力。
```
