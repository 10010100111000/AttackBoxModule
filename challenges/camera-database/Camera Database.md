---
category: Web Security
tags:
  - SQLi
summary: 监控服务器承载多项业务，请辨认真实管理应用并检查其系统权限。
level: hard
lab: pebbles
---

一台视频监控服务器对外提供多项服务。维护人员希望确认监控平台的管理功能是否严格遵守系统权限边界。请从可访问的业务入口开始，完成对这台主机最终权限的验证。

~~~quiz
title: 监控主机最终权限
kind: flag
prompt: |
  提交从监控主机最高权限下取得的完整 Flag。
answer: "TTP{6iecahkppv6yo7pd}"
match: trim
hint: |
  比较日志查询请求中不同参数对服务端响应的影响，留意异常响应与正常查询之间的差异。
~~~
