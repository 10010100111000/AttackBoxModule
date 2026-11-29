---
summary: 已取得 user 的 SSH shell。审计 root 授权的 Python 远程管理脚本及其异常处理。
level: medium
lab: forge
---

# Remote Manage

## 前置条件

先完成 SSH Foothold，取得 user 的 SSH shell。本题只考察 SSH 之后的本地权限边界，不需要重新完成 SSRF 或 FTP。

## 场景

user 可以免密运行一个 root 权限的 Python 远程管理程序。该程序通过本地 TCP 服务提供交互式菜单，并在异常时启动 Python 调试器。

## 任务

分析 sudo 授权程序的完整执行流程，触发其异常处理路径，并在 root 权限下读取 Root Flag。

~~~quiz
title: PDB
kind: flag
prompt: |
  利用 root 权限运行的 Python 调试器取得 Root Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 不要只看菜单功能。检查异常处理时调试器使用的标准输入、标准输出和进程权限。
~~~
