---
category: Linux Privilege Escalation
tags:
  - Cron
  - SSH
summary: 一项定期执行的脚本审阅任务，会在另一个账户的上下文中启动交互式工具。
level: medium
lab: shared
---

Shared Market 的公开商店依赖一项定期执行的脚本审阅任务。请从商店入口开始，检查业务数据与主机账户之间的边界，再审查该任务的执行方式、工作目录和程序启动行为，确认普通账户是否能够影响另一个账户的执行上下文。

**访问入口：** `https://shared.trytopwn.test/`

请先将靶机 IP 与 `shared.trytopwn.test` 建立 hosts 映射。

~~~quiz
title: 获取定期任务账户的 Flag
kind: flag
prompt: |
  从公开商店入口开始完成必要的主机访问路径，提交定期任务所使用账户持有的完整 User Flag。
hint: |
  关注定时任务以哪个账户执行、从哪个工作目录启动程序，以及该程序启动时会加载哪些内容。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
