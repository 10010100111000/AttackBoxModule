---
category: Linux Privilege Escalation
tags:
  - Consul
summary: 检查同一主机上的内部服务与权限配置，完成从 Web 入口到 Root 的安全评估。
level: medium
lab: heal
---

Heal 将在线应用、调查管理和内部基础设施服务部署在同一主机上。维护团队希望确认普通本地账户能否影响以高权限运行的内部服务。

从 `http://heal.ttp` 开始完成整条评估链，最终取得系统 Root 权限，并提交各阶段对应的 Flag。

~~~quiz
title: LimeSurvey 扩展执行结果
kind: flag
prompt: |
  提交通过 LimeSurvey 扩展执行阶段取得的完整 Flag。
match: trim
answer: "TTP{m7q2v5k3n6x4p2ra}"
~~~

~~~quiz
title: 普通用户的个人目录
kind: flag
prompt: |
  提交通过 SSH 访问目标普通账户后，从其个人目录中取得的完整 Flag。
match: trim
answer: "TTP{c4n7p2w5r6x3m7qa}"
~~~

~~~quiz
title: Consul 服务检查结果
kind: flag
prompt: |
  提交通过本机内部服务以 Root 身份读取到的完整 Flag。
hint: 取得普通 SSH 会话后，检查回环地址上的 Consul Agent 服务注册接口，留意服务对象中的健康检查命令参数，以及它在目标系统中的执行身份。
answer: "TTP{z6h3k5m2v7q4p6bc}"
match: trim
~~~
