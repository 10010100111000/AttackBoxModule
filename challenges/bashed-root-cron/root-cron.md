---
summary: 从公开网站开始，独立完成 Web 执行、账户切换和定期任务审计，取得 Root Flag。
level: medium
lab: bashed
---

# 场景

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开网站开始，发现开发目录中的原始 PHPBash 工具并取得 Web 服务账户执行能力，再调查系统账户、脚本目录和定期执行的维护任务。

请检查这些脚本的所有权、可写权限与执行身份，判断是否存在权限边界错误。

**访问入口：** `http://<靶机IP>:80/`。

# 任务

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
