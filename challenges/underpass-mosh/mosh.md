---
summary: 调查普通用户的本地权限配置并取得 Linux 管理员权限。
level: easy
lab: underpass
---

# Underpass — Linux 权限审计

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。先自行枚举目标的网络服务与业务入口，找到可用的普通 Linux 账户访问途径；取得该账户后，再调查本地授权和程序行为，完成系统权限审计。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在同一台目标主机中，从普通用户访问继续审查系统授权，提交系统最高权限阶段的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 从 sudo -l 的允许命令入手，研究 Mosh 服务端如何创建独立终端会话，以及会话数据如何通过 UDP 传输。
~~~
