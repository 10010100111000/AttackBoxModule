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

**访问入口：** `http://<靶机IP>:80/`。

本题从全新靶机实例开始，不依赖 Web Challenge 的完成记录、会话或已取得的主机权限。请从公开入口重新发现开发工具，取得 www-data 执行能力，再检查本地授权和系统维护任务，最终取得容器 Root Flag。

~~~quiz
title: Scheduled Maintenance
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{paki4ivaoqs5rej6}"
match: trim
hint: |
  通过 phpbash 取得 www-data 执行能力后，检查 sudo 授权并以 scriptmanager 身份检查 /scripts。留意脚本的写入权限、root 所有的输出文件及其更新时间，判断系统是否会执行低权限账户能够修改的脚本。
~~~
