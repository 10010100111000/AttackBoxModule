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
title: 内容管理服务器的普通用户
kind: flag
prompt: |
  请提交 Race 主机上普通 Linux 用户持有的完整 User Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: 获得应用侧访问后，继续观察主机上与站点相关的服务和账户信息。
~~~

~~~quiz
title: 内容管理服务器的系统管理员
kind: flag
prompt: |
  请提交 Race 主机系统管理员持有的完整 Root Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: 关注系统维护任务对文件的检查与后续使用是否始终针对同一个对象。
~~~
