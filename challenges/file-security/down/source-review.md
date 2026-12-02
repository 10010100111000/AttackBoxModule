---
summary: 调查网站检测服务如何处理输入地址，读取服务器上的用户阶段 Flag。
level: easy
lab: down
---

# Source Review

## 场景

网站检测器允许用户输入 URL，服务器随后返回目标站点是否在线。请评估这个网络探测功能能访问哪些资源。

## 任务

在不获取管理账户权限的前提下，找到并提交 Web 用户阶段 Flag。

~~~quiz
title: Source Review
kind: flag
prompt: |
  通过公开网络检测服务调查主机文件并提交 User Flag。
answer: "TTP{mhgr354or3l53zrg}"
match: trim
hint: 分析实际探测程序接受的地址格式，以及服务端对输入的过滤。
~~~
