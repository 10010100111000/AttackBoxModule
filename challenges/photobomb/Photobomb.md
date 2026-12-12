---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - PATH Hijacking
summary: "照片打印服务同时承担图片处理与系统维护，请审查这两项职责之间的权限边界。"
level: medium
lab: photobomb
---

Photobomb 为客户提供在线照片打印服务。用户可以选择图片、设置尺寸并下载处理后的文件。请从公开服务开始，调查打印应用与系统维护任务之间的权限边界，最终取得应用运行账户和系统管理员两个目标。

~~~quiz
title: 确认应用执行身份
kind: question
prompt: |
  打印请求触发的命令以哪个 Linux 用户身份运行？
answer: "wizard"
match: trim
hint: |
  观察命令执行结果中的 UID 和用户名，不要把 Nginx 代理进程与应用进程混为一谈。
~~~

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
title: 获取应用运行用户的 Flag
kind: flag
prompt: |
  提交照片打印应用运行用户对应的完整 Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: 比较正常图片处理的输入与结果。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: 比较维护操作的授权范围与实际运行环境。
~~~
