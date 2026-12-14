---
summary: 检查系统定时任务和执行文件的权限关系，获得 Linux Root Flag。
level: medium
lab: cronos
---

# Cron Audit

Cronos 提供 DNS、Web 业务和 Linux 主机维护服务。请从靶机初始状态开始，自行侦察对外服务，发现 DNS 区域与公开 Web 站点，再调查隐藏管理站点的真实认证流程。通过网络诊断功能取得 Web 服务账户执行权限后，检查本机定时任务及其调用文件的所有权和可写权限，完成 Root 阶段验证。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

~~~quiz
title: Cron Root Flag
kind: flag
prompt: |
  调查本机定时任务与可写文件，获得 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 对照定时任务的执行身份和被执行程序的文件权限。
~~~
