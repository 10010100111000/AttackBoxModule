---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 开发团队留下的服务器即将移交。交接记录很短，维护任务却可能比预想的复杂。
level: medium
lab: bashed
---

**工单 #1842：旧服务器移交前检查**

申请部门：基础设施运维组

问题描述：

旧开发服务器即将转交给运维团队。原负责人表示，开发阶段使用的临时资源已经清理，但无法提供清理记录。运维组要求在正式接管前确认服务器当前状态。

备注：请不要仅凭口头说明关闭工单。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  留意主机上的日常维护工作，以及低权限账户能够影响哪些由系统执行的内容。
~~~
