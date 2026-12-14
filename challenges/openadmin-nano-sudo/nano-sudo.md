---
summary: "普通用户能够维护部分受保护的系统资料，这项授权的实际范围有多大？"
level: easy
lab: openadmin
---

# Nano Sudo

OpenAdmin 主机提供网络资产管理和其他运维功能。请从靶机初始状态开始，自行侦察公开业务与主机服务，沿着真实应用路径取得普通 Linux 用户访问权限，再核对该账户获准执行的系统维护操作与实际能力，完成系统管理员阶段的验证。题面不预先提供域名、端口清单、SSH 服务信息或已有用户立足点。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: 了解被授权程序的完整用途与交互方式。
~~~
