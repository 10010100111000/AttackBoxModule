---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 主机的日常维护任务需要处理备份文件。检查维护账户能够触发的操作，以及这些操作与系统管理权限之间的边界。
level: medium
lab: usage
---

Daily Blogs 提供公开文章、账户恢复和独立的管理界面。请从靶机初始状态开始，自行侦察公开业务入口，检查账户恢复流程和管理功能，沿着真实应用路径取得普通 Linux 用户访问权限，再调查本机维护账户及其备份授权。题面不预先提供管理后台会话、SSH 凭据或已有 Shell。

请从分配的靶机初始状态开始，自行侦察公开服务和业务入口。如果服务器返回重定向，请根据响应中的主机名配置本地解析；管理界面的主机名需要通过实际业务和 HTTP 资产枚举发现。

~~~quiz
title: Archive Maintenance
kind: flag
prompt: |
  提交系统最高权限账户持有的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
~~~
