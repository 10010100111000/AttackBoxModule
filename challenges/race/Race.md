---
category: Linux Privilege Escalation
tags:
  - SSTI
  - SSH
  - TOCTOU
summary: 一个内容管理站点与其 Linux 主机共同承载着内部业务。请检查应用、账户和系统维护任务之间的信任边界。
level: hard
lab: race
---

# Race

## 场景

一个内容管理站点提供公开页面与内部内容维护功能，相关服务运行在 Linux 主机上。站点团队希望对应用访问、普通账户和系统管理权限进行一次完整审计。

## 任务

Race 是一个内容管理站点，相关业务运行在一台 Linux 主机上。你受邀检查这套系统的安全性，确认公开应用与主机维护机制之间是否存在权限边界问题。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  完成 Race Web 阶段的安全评估，提交该阶段取得的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: |
  从站点公开的系统状态信息和内容管理功能入手，检查用户可编辑的页面内容在服务器端如何处理。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  通过 SSH 登录 max 后，提交其主目录中保存的完整 User Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: |
  检查系统维护任务如何访问备份文件，以及普通用户能否从其运行记录或文件权限中发现可用于主机访问的凭据。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: |
  检查定时任务对文件的验证与后续使用是否存在时间差，以及低权限用户能否影响两次操作之间的文件状态。
~~~
