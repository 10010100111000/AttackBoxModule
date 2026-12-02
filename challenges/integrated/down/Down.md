---
summary: 从公开网络检测服务开始，追踪 Web 文件读取、远程执行、主机凭据与 Linux 权限边界。
level: medium
lab: down
---

# Down

## 场景

一家网络监控服务提供网站可用性检测。你只有目标主机地址，需从公开功能开始调查其诊断方式和运行环境。

## 任务

1. 从 Web 服务调查并提交 User Flag。
2. 继续分析目标主机中应用用户能够接触到的信息，完成本地账户登录和权限提升，提交 Root Flag。

~~~quiz
title: User Flag
kind: flag
prompt: |
  调查 Web 服务并取得用户阶段 Flag。
answer: "TTP{mhgr354or3l53zrg}"
match: trim
hint: 先观察 URL 检测的真实行为，再分析源码中是否存在未公开的功能。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  继续从应用身份调查本地凭据与账户权限，提交 Root Flag。
answer: "TTP{a4ps7u2ql6evx3nr}"
match: trim
hint: 检查主机上的用户目录、凭据存储与可用的系统管理权限。
~~~
