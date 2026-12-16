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

从全新靶机的公开 HTTP 入口开始，独立完成站点调查并取得普通 Linux 用户阶段的访问证明，再进一步完成Root 权限阶段的验证。本题不依赖「Race Web」Challenge 的完成记录或已有会话。

**访问入口：** `http://<靶机IP>/`（HTTP/80，站点应用位于 `/racers/`）。不需要额外的 hosts 映射。

~~~quiz
title: User Flag
kind: flag
prompt: |
  提交 Race 主机普通 Linux 用户阶段对应的完整 Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: 获得应用侧访问后，继续观察主机上与站点相关的服务和账户信息。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交 Race 主机Root 阶段对应的完整 Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: 关注系统维护任务对文件的检查与后续使用是否始终针对同一个对象。
~~~
