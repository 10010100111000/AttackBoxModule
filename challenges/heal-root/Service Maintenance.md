---
title: Service Maintenance
difficulty: Medium
category: Linux
lab: heal
tags:
  - Linux Basics
  - Linux Privilege Escalation
  - Consul
summary: 检查本机管理服务的运行身份与健康检查策略，判断普通账户能否影响高权限服务执行的任务。
---

# Service Maintenance

从平台的业务入口开始调查，取得普通 Linux 账户后，再检查本机服务发现与健康检查组件的管理接口和运行权限。判断普通账户能否影响跨越本地权限边界的服务任务。

取得目标系统的 root 权限，并提交对应的 Flag。

~~~hint
id: heal-root-hint-1
title: Look beyond exposed ports
content: 检查本机监听的服务接口。部分管理端口只绑定在 loopback，并不会出现在远程端口扫描结果中。
~~~

~~~hint
id: heal-root-hint-2
title: Review service checks
content: 关注健康检查任务的执行身份，以及普通账户能否通过本机 Agent API 注册或修改任务。
~~~

~~~quiz
id: heal-root-web-flag
type: flag
question: 提交从平台应用服务中取得的 Web Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
~~~

~~~quiz
id: heal-root-user-flag
type: flag
question: 提交从普通 Linux 账户中读取的 User Flag。
answer: "TTP{c4n7p2w5r6x3m7qa}"
~~~

~~~quiz
id: heal-root-flag
type: flag
question: 提交从目标系统 root 权限下读取的 Root Flag。
answer: "TTP{z6h3k5m2v7q4p6bc}"
~~~
