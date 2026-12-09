---
summary: Nocturnal 的主机承载日常运维功能，请审查普通系统用户与管理员之间的权限边界。
level: medium
lab: nocturnal
---

# Nocturnal ISPConfig

这是同一台 Nocturnal 主机上的系统权限练习，需要先取得普通系统用户访问权限。

运营团队将部分维护功能保留在主机内部。请审查这些功能及其授权，取得系统管理员对应的 Flag。

```quiz
title: Nocturnal ISPConfig
kind: flag
prompt: |
  提交 Nocturnal 主机系统管理员持有的完整 Root Flag。
answer: "TTP{wargz3fx4rtsbav6}"
match: trim
hint: 比较对外业务和内部维护功能的访问条件。
```
