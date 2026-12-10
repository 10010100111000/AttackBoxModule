---
summary: "监控服务器承载多项业务，请辨认真实管理应用并检查其系统权限。"
level: hard
lab: pebbles
---

一台视频监控服务器对外提供多个服务，不同页面承担着不同职责。请从实际开放的服务和正常页面开始，了解监控管理业务，审查其与系统管理员之间的权限边界。

目标是系统最高权限阶段的 Flag。

~~~quiz
title: 获取监控主机管理员的 Flag
kind: flag
prompt: |
  提交监控主机最高权限阶段对应的完整 Flag。
answer: "TTP{6iecahkppv6yo7pd}"
match: trim
hint: 先确认公开业务服务，再比较管理功能的正常操作与反馈。
~~~
