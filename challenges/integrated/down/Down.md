---
summary: 从公开的网站检测服务开始，分析远程探测工具如何处理不可信参数，并调查执行权限。
level: easy
lab: down
---

# Down

## 场景

一家网络监控服务提供在线网站可用性检测。用户只需输入目标 URL，即可查看服务端探测结果。

## 任务

从正常业务功能与 HTTP 请求开始，判断服务器如何处理地址和诊断参数。调查检测过程中的输入边界，找到并提交 User Flag。

当前 Docker 版本考察 Web 检测与应用服务账户的权限；不包含原题后续 SSH 或 Root 阶段。

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  分析公开网络检测服务，获取存放在目标环境中的 User Flag。
answer: "TTP{mhgr354or3l53zrg}"
match: trim
hint: 对比正常检测行为和服务端命令调用方式，留意公开页面之外的诊断功能。
~~~
