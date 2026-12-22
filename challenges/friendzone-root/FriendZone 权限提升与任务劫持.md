---
category: Linux Privilege Escalation
tags:
  - Cron
  - SMB
  - DNS
  - LFI
summary: "从外部入口出发，完整排查 FriendZone 主机的网络服务、应用配置与定时任务权限边界，验证本地最高权限隔离。"
level: easy
lab: friendzone
---

FriendZone 主机承担了多域名 Web 服务与内部文件共享任务。请从给定目标独立开展评估，梳理外部服务暴露面、系统用户凭据隔离以及高权限定时任务的执行依赖，验证主机权限边界。

~~~quiz
title: 凭据文件所在的共享目录
kind: question
prompt: |
  在匿名可访问的网络共享中，包含管理后台测试账号凭据的共享名称是什么？
answer: "general"
match: ignore-case
hint: |
  检查目标主机开放的文件共享服务与匿名可读共享内容。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交 `/home/friend/user.txt` 中保存的完整 Flag。
answer: "TTP{friendzone_user_e4a1c9b2}"
match: trim
hint: |
  结合 DNS 区域传输、后台登录、文件包含与可写共享目录获取初始执行权限，并在 Web 根目录周边排查数据库配置信息。
~~~

~~~quiz
title: 高权限定时任务脚本路径
kind: question
prompt: |
  系统高权限定时任务周期性执行的管理员脚本完整路径是什么？
answer: "/opt/server_admin/reporter.py"
match: trim
hint: |
  使用普通用户凭据登录后，排查 `/opt` 目录下的管理员脚本及系统周期性任务进程。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 `/root/root.txt` 中保存的完整 Flag。
answer: "TTP{friendzone_root_7f3d8a05}"
match: trim
hint: |
  检查高权限 Python 脚本导入的标准库模块权限，验证是否存在可被当前用户修改的依赖文件。
~~~
