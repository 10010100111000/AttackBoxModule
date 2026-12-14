---
summary: 检查系统定时任务和执行文件的权限关系，获得 Linux Root Flag。
level: medium
lab: cronos
---

# Cron Audit

## 场景

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的 Web 服务账户权限。先通过目标 DNS 和 HTTP 服务发现管理站点，完成登录与命令执行，再调查系统定时运行的应用维护任务及程序文件的所有权配置。

## 任务

**初始入口：** 目标 IP 的 TCP/UDP 53（DNS）和 TCP/80（HTTP）。独立完成前置网络与 Web 调查后，通过真实 Linux 定时任务的权限关系，获得目标容器内部 root 权限并提交 Root Flag。

~~~quiz
title: Cron Root Flag
kind: flag
prompt: |
  调查本机定时任务与可写文件，获得 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 对照定时任务的执行身份和被执行程序的文件权限。
~~~
