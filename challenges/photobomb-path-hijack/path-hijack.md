---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - PATH Hijacking
summary: "照片打印服务包含一项系统维护任务，请审查它的授权范围与外部程序调用方式。"
level: medium
lab: photobomb
---

Photobomb 的照片处理服务和系统维护任务运行在同一主机上。请从靶机初始状态开始调查公开服务，逐步确认应用执行身份、维护任务的授权范围，以及高权限脚本如何调用外部程序。最终取得系统管理员权限并提交 Root Flag。

~~~quiz
title: 识别维护脚本调用
kind: question
prompt: |
  维护脚本处理原始图片时调用的外部程序名称是什么？
answer: "find"
match: trim
hint: |
  检查维护脚本末尾处理原始图片的命令，注意它是否使用绝对路径。
~~~

~~~quiz
title: Maintenance Path
kind: flag
prompt: |
  审查系统维护任务的权限边界，取得 root 权限并提交 Root Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: 比较维护操作的授权范围与实际执行环境。
~~~
