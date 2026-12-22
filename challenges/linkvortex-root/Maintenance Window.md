---
category: Linux Privilege Escalation
level: easy
lab: linkvortex
summary: 一台运行博客服务的 Linux 主机将部分维护操作委托给低权限账户。请从公开入口建立初始访问，检查本地权限边界并完成权限提升。
tags:
  - Sudo
  - SSH
  - Credential Reuse
---

BitByBit Hardware 的维护主机近期出现了越权访问风险。请从公开 Web 入口开始，独立完成必要的主机访问步骤，再检查本地特权操作与文件处理行为，最终取得系统最高权限。

~~~quiz
title: 系统最高权限 Flag
kind: flag
prompt: |
  完成主机本地权限提升后，提交取得的完整 Root Flag。
answer: "TTP{r7xk2m5v3q6dpc4a}"
match: trim
hint: |
  取得低权限 Shell 后，检查 sudo 授权的脚本。关注脚本检查的链接目标与后续读取的文件是否始终一致。
~~~
