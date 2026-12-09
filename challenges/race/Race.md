---
category: Linux Privilege Escalation
tags:
  - TOCTOU
summary: 一个内容管理站点与其 Linux 主机共同承载着内部业务。请检查应用与主机之间的信任边界。
level: hard
lab: race
---

# Race

## 场景

一个内容管理站点提供公开页面与内部内容维护功能，相关服务运行在 Linux 主机上。站点团队希望对应用访问、普通账户和系统管理权限进行一次完整审计。

## 任务

在同一台靶机上完成两个递进目标：取得普通 Linux 用户阶段的访问证明，并进一步完成系统管理员权限阶段的验证。

~~~quiz
title: User Flag
kind: flag
prompt: |
  提交 Race 主机普通 Linux 用户阶段对应的完整 Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交 Race 主机系统管理员阶段对应的完整 Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
~~~
