---
category: Linux Privilege Escalation
tags:
  - Cron
  - SMB
  - DNS
  - LFI
summary: "FriendZone 的自动报告服务即将交接，旧维护账户与系统任务配置仍需核对，请确认主机权限边界。"
level: easy
lab: friendzone
---

FriendZone 的运维团队准备交接自动报告服务。旧维护账户仍在使用，报告程序及其运行依赖也需要重新核对。请从公开门户开始，独立完成主机维护流程检查，确认普通账户与系统级任务之间的权限边界。

~~~quiz
title: 后台凭据所在的共享目录
kind: question
prompt: |
  哪个可匿名读取的共享目录保存了门户后台使用的测试凭据？
answer: "general"
match: ignore-case
hint: |
  检查主机公开的文件共享，留意与后台维护有关的文本资料。
~~~

~~~quiz
title: 普通维护账户的用户标记
kind: flag
prompt: |
  提交通过普通维护账户访问到的完整 Flag。
answer: "TTP{friendzone_user_e4a1c9b2}"
match: trim
hint: |
  取得普通账户访问后，检查该账户个人目录中的验证记录。
~~~

~~~quiz
title: 自动报告程序的脚本路径
kind: question
prompt: |
  系统定时运行的自动报告程序，其 Python 脚本完整路径是什么？
answer: "/opt/server_admin/reporter.py"
match: trim
hint: |
  检查系统级任务的执行配置，并确认它调用的程序文件。
~~~

~~~quiz
title: 系统维护权限标记
kind: flag
prompt: |
  提交完成主机维护权限核查后取得的 Root Flag。
answer: "TTP{friendzone_root_7f3d8a05}"
match: trim
hint: |
  检查报告程序依赖的 Python 模块及其文件权限，确认普通维护账户能否影响系统级任务的执行结果。
~~~
