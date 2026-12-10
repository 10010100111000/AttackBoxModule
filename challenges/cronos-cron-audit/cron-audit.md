---
summary: 检查系统定时任务和执行文件的权限关系，获得 Linux Root Flag。
level: medium
lab: cronos
---

# Cron Audit

## 场景

你已经取得 Linux Web 服务账户的执行权限。系统定时运行某些应用维护任务，但任务与程序文件的所有权配置并不一致。

## 任务

通过真实 Linux 定时任务的权限关系，获得目标容器内部 root 权限并提交 Root Flag。

~~~quiz
title: Cron Root Flag
kind: flag
prompt: |
  调查本机定时任务与可写文件，获得 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 对照定时任务的执行身份和被执行程序的文件权限。
~~~
