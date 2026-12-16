---
category: Linux Privilege Escalation
tags:
  - Info Disclosure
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

从全新靶机实例的公开 HTTP 入口开始，独立完成 Web、普通 Linux 用户和 Root 三个阶段的安全评估，并分别提交对应 Flag。三个阶段使用同一台目标主机。

**访问入口：** `http://<靶机IP>:80/`（HTTP/80，站点应用位于 `/racers/`）。不需要额外的 hosts 映射。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  完成 Race Web 阶段的安全评估，提交该阶段取得的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: |
  检查公开状态页面展示的进程信息，留意备份脚本的命令行参数；进入 Grav 管理界面后，再检查页面编辑功能如何处理保存和渲染的模板内容。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  通过 SSH 登录 race_user 后，提交其主目录中保存的完整 User Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: |
  检查 Web 阶段可读取的备份脚本和相关配置，确认其中是否保留了可用于主机登录的账户凭据。取得 SSH 会话后，核对实际登录身份。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: |
  检查 root 定时任务对备份文件的完整性校验和后续执行是否针对同一个文件对象；关注文件在检查与使用之间是否可能发生变化。
~~~
