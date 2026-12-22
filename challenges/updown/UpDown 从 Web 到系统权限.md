---
category: Linux Privilege Escalation
level: medium
lab: updown
summary: 站点监控服务保留了旧版开发入口，主机上也存在供维护人员使用的本地检测程序。请评估应用与系统维护边界，确认主机是否能抵御连续的权限滥用。
tags:
  - File Upload
  - LFI
  - SUID
  - Sudo
---

一套站点监控服务正在运行，开发团队希望确认旧版部署遗留是否会影响主机安全。请从服务入口开始调查，逐步验证应用运行身份、本地维护程序和系统管理权限，最终完成主机安全评估。

~~~quiz
title: 开发预览访问控制请求头
kind: question
prompt: |
  根据开发站点的访问控制配置，识别用于开放预览入口的自定义 HTTP 请求头名称。
answer: "Special-Dev"
match: trim
hint: |
  检查开发资源的访问控制规则，以及规则引用的请求环境变量。
~~~

~~~quiz
title: PHP 运行时保留的进程创建函数
kind: question
prompt: |
  检查 PHP 运行时配置，在常见命令执行函数被禁用后，仍可用于启动子进程的函数是什么？
answer: "proc_open"
match: trim
hint: |
  比较 phpinfo 中的 disable_functions 配置与实际可用函数。
~~~

~~~quiz
title: 站点批量检测服务的执行权限标记
kind: flag
prompt: |
  从站点批量检测功能取得服务端执行权限后，提交该运行身份可读取的验证标记。
answer: "TTP{updown_web_9d4b7c2a}"
match: trim
hint: |
  检查上传文件的处理方式、PHP 页面加载机制，以及 PHP 运行时实际允许使用的功能。
~~~

~~~quiz
title: developer 用户目录中的权限标记
kind: flag
prompt: |
  取得 developer 账户后，提交其用户目录中的验证标记。
answer: "TTP{updown_user_4f8a2c6e}"
match: trim
hint: |
  检查 Web 服务账户能够执行的本地程序，关注程序的文件权限、运行身份和输入处理方式。
~~~

~~~quiz
title: root 账户目录中的主机验证标记
kind: flag
prompt: |
  完成本地权限提升后，提交 root 账户目录中的验证标记。
answer: "TTP{updown_root_7b3e1d95}"
match: trim
hint: |
  检查 developer 账户的 sudo 授权范围，以及获准执行的安装工具如何处理本地包。
~~~
