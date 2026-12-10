---
summary: 已取得 dvir 账户的命令执行能力。检查 sudo 授权的系统检查脚本及其外部脚本调用方式。
level: medium
lab: htb-headless
---

# Syscheck

## 场景

系统管理员为 dvir 账户配置了一个免密执行的系统检查工具。该工具会收集内核、磁盘和系统负载信息，并在需要时尝试启动数据库初始化脚本。

## 前置条件

先完成 Report Review，取得 dvir 用户的 shell。本题只考察该账户之后的本地权限边界，不需要重新完成 Web 初始访问。

## 任务

检查 sudo 授权的程序及其调用的辅助脚本。利用工作目录与相对路径之间的权限边界问题取得 root 权限，提交 Root Flag。

~~~quiz
title: Relative Path
kind: flag
prompt: |
  利用 sudo 授权的 /usr/bin/syscheck 对相对路径脚本的调用方式取得 root 权限，并提交 Root Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 确认 syscheck 的当前工作目录，并检查该目录中是否存在可以由 dvir 控制的同名文件。
~~~
