---
summary: 从靶机初始状态开始，审计 sudo 授权并获取独立 Root Flag。
level: medium
lab: down
---

# Privilege Audit

网络监控服务提供 URL 检查和 TCP 诊断功能，主机还使用真实的 PSWM 密码库保存账户凭据。请从靶机初始状态开始，自行侦察公开服务并完成必要的 Web 与本地凭据调查，取得普通 Linux 用户访问权限后，再检查该账户的系统管理授权。题面不预先提供域名、端口清单、SSH 服务信息、账户凭据或已有 Shell。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  通过目标上的真实 sudo 授权获得 root 权限，提交 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 先用当前账户检查 sudo 权限及其认证要求。
~~~
