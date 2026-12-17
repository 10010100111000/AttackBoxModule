---
category: Linux Privilege Escalation
tags:
  - Web Shell
  - Sudo
  - Cron
summary: 开发团队留下的服务器即将移交。交接记录很短，维护任务却可能比预想的复杂。
level: easy
lab: bashed
---

**工单 #1842：旧服务器移交前检查**

申请部门：基础设施运维组

问题描述：

旧开发服务器即将转交给运维团队。原负责人表示，开发阶段使用的临时资源已经清理，但无法提供清理记录。运维组要求在正式接管前确认服务器当前状态。

备注：请不要仅凭口头说明关闭工单。

你被请来确认这台机器是否真的已经准备好交接。

~~~quiz
title: arrexel 用户 Flag
kind: flag
prompt: |
  提交 arrexel 用户主目录中保存的完整 User Flag。
answer: "TTP{wwbukzq7xisxgmmf}"
match: trim
hint: |
  从公开站点留下的开发资源入手，确认 Web Shell 的实际执行身份，并取得该身份能够读取的用户阶段 Flag。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  检查当前账户能够使用的高权限操作，并观察计划任务执行的文件是否受到低权限账户影响；留意相关文件的所有者、权限和更新时间。
~~~
