---
summary: 从 www-data 读取 SQLite 用户数据，恢复 Tobias 的 MD5 密码并通过 SSH 取得本地用户权限。
level: easy
lab: nocturnal
---

# 场景

你已经取得 www-data 权限。站点目录中存在环境配置文件和 SQLite 数据库，应用本身也使用了较弱的密码存储方式。

# 任务

从配置文件定位数据库，提取 Tobias 的密码摘要并离线恢复明文。使用 SSH 登录 Tobias 账户，读取用户目录中的 Flag。

```quiz
title: Nocturnal SSH
kind: flag
prompt: 恢复 Tobias 的 SSH 凭据并读取 /home/tobias/user.txt，提交其中的 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: 先从 .env 确认数据库路径，再检查 users 表中的 password 字段和摘要算法。
```
