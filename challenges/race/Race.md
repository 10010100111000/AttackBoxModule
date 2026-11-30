---
category: 综合渗透
tags:
  - 信息泄露
  - Grav CMS
  - 密码重置
  - Twig SSTI
  - SSH
  - Linux 提权
  - TOCTOU
  - FIFO
summary: 从系统信息页面和 Grav CMS 站点开始，调查备份流程、账户恢复机制与 Linux 主机上的权限边界。
level: hard
lab: race
---

# Race

## 场景

一个内容管理站点提供公开页面、管理入口和系统信息页面。备份服务仍在运行，站点管理员也保留了账户恢复功能。请从公开服务开始，逐步调查这些功能之间的关系，并继续审计获得初始访问后的 Linux 环境。

## 任务

1. 从 Web 服务和 Grav CMS 的正常功能中发现可利用的配置与授权问题，取得普通系统用户权限并提交 User Flag。
2. 从普通用户继续检查系统任务、文件权限和脚本完整性验证机制，取得 root 权限并提交 Root Flag。

~~~quiz
title: User Flag
kind: flag
prompt: |
  完成 Web 初始访问并通过凭据发现建立 SSH 用户立足点，提交 max 用户的 Flag。
answer: "TTP{qhtgg7narqdr262u}"
match: trim
hint: 先检查系统信息页面中的进程列表，再研究 Grav 管理后台的备份与账户恢复功能。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  从 max 用户继续审计系统定时任务与脚本校验流程，取得 root 权限并提交 Root Flag。
answer: "TTP{siibp7ktejv6zibw}"
match: trim
hint: 关注校验与执行之间的文件路径是否可能发生变化，以及命名管道对读取行为的影响。
~~~
