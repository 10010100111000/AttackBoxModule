---
summary: 调查普通用户的本地权限配置并取得 Linux 管理员权限。
level: easy
lab: underpass
---

# Underpass — Linux 权限审计

从分配的靶机初始状态开始，自行侦察对外服务与业务入口，识别真实的网络管理服务和 daloRADIUS 管理应用，沿着公开数据与账户线索取得普通 Linux 用户访问权限，再调查本地授权和 Mosh 程序行为，寻找有效的管理员权限提升途径。题面不预先提供域名、端口清单、SSH 服务信息、账户凭据或已有 Shell。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成从靶机初始状态开始的独立攻击路径，提交系统最高权限阶段的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 从实际取得的普通用户会话中检查 sudo 允许命令，研究被授权程序的工作模式与网络行为。
~~~
