---
summary: Nocturnal 的主机承载日常运维功能，请审查普通系统用户与管理员之间的权限边界。
level: medium
lab: nocturnal
---

# Nocturnal ISPConfig

Nocturnal 的文件共享应用、主机账户和内部运维面板共同构成一条完整的安全评估路径。请从靶机初始状态开始，自行侦察对外服务与公开业务入口，完成文档访问、应用服务执行和普通系统用户访问，再检查内部运维功能及其授权，取得系统管理员权限。题面不预先提供域名、端口清单、SSH 服务信息或内部管理面板入口。

~~~quiz
title: Nocturnal ISPConfig
kind: flag
prompt: |
  提交 Nocturnal 主机系统管理员持有的完整 Root Flag。
answer: "TTP{wargz3fx4rtsbav6}"
match: trim
hint: 比较对外业务和内部维护功能的访问条件。
~~~
