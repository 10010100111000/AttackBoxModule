---
category: Linux Privilege Escalation
tags:
  - SSTI
  - SSH
  - TOCTOU
summary: 一次完整的安全审计需要覆盖应用账户、远程访问与系统维护任务之间的权限边界。
level: hard
lab: race
---

# 系统维护审计

Race 的内容管理平台需要进行一次完整安全复核。请从目标初始状态开始，调查应用与主机之间的安全边界，并最终取得目标系统的最高权限。

~~~quiz
title: 应用执行标记
kind: flag
prompt: |
  完成公开应用的安全评估，提交从应用访问边界中取得的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: |
  从站点公开的系统状态信息和内容管理功能入手，检查用户可编辑的页面内容在服务器端如何处理。
~~~

~~~quiz
title: 普通账户访问标记
kind: flag
prompt: |
  取得普通系统账户的 SSH 访问权限后，提交该账户主目录中的完整 Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: |
  检查系统维护任务如何访问备份文件，以及普通用户能否从其运行记录或文件权限中发现可用于主机访问的凭据。
~~~

~~~quiz
title: 主机最高权限标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: |
  检查定时任务对文件的验证与后续使用是否存在时间差，以及低权限用户能否影响两次操作之间的文件状态。
~~~
