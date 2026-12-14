---
summary: 从靶机初始状态开始检查 Web 业务与系统维护任务之间的权限边界。
level: medium
lab: bashed
---

# Root Cron

一台服务器提供简单的网站，页面提到开发团队仍在维护内部工具。主机上还存在一个由开发团队维护的脚本目录，以及定期执行的系统维护任务。

请从分配的靶机初始状态开始，自行侦察公开服务与业务入口，通过实际应用路径取得 Web 服务账户的命令执行能力，再检查脚本目录的所有权、可写权限与任务执行身份，判断是否存在权限边界错误。题面不预先提供域名、端口清单或已有 Shell。

利用真实的本地权限配置取得 root 权限，并提交 Root Flag。

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  调查当前账户能够影响的脚本与后台维护任务，取得 root 权限并提交 Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: 区分脚本的修改权限与脚本实际运行时的身份。
~~~
