---
category: Linux Privilege Escalation
tags:
  - Consul
summary: 检查本机管理服务的运行身份与健康检查策略，判断普通账户能否影响高权限服务执行的任务。
level: medium
lab: heal
---

# Service Maintenance

该主机运行着服务发现与健康检查组件。以普通用户身份检查本机服务的管理接口和运行权限，确认是否存在跨越本地权限边界的配置问题。

取得目标系统的 root 权限，并提交对应的 Flag。

~~~quiz
title: 平台应用数据
kind: flag
prompt: |
  提交从平台应用服务中取得的完整 Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
hint: |
  简历导出服务保存着账户记录。检查账户摘要的格式，并确认恢复的凭据是否能用于问卷管理后台。
match: trim
~~~

~~~quiz
title: 主机账户访问
kind: flag
prompt: |
  提交从普通 Linux 账户中读取的完整 Flag。
answer: "TTP{c4n7p2w5r6x3m7qa}"
hint: |
  检查问卷服务的数据库连接配置，并验证该凭据是否被主机上的普通账户复用。
match: trim
~~~

~~~quiz
title: 系统服务执行权限
kind: flag
prompt: |
  提交通过目标系统最高权限边界取得的完整 Flag。
answer: "TTP{z6h3k5m2v7q4p6bc}"
hint: |
  从本机监听的服务接口入手，检查健康检查任务由哪个系统账户执行，以及普通账户能否注册任务。
match: trim
~~~
