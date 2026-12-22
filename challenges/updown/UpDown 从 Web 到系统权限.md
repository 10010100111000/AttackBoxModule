---
category: Linux Privilege Escalation
level: medium
lab: updown
summary: 站点监控服务保留了旧版开发入口，主机上也存在供维护人员使用的本地检测程序。请评估应用与系统维护边界，确认主机是否能抵御连续的权限滥用。
tags:
  - File Upload
  - LFI
  - PHP Code Injection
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
title: 本地检测程序使用的 Python 主版本
kind: question
prompt: |
  检查本地站点检测程序调用的解释器，确认其 Python 主版本。
answer: "2"
match: trim
hint: |
  观察程序的语法特征与实际启动的解释器，不要仅凭文件扩展名判断。
~~~

~~~quiz
title: 普通用户权限标记
kind: flag
prompt: |
  取得 developer 账户后，提交该账户对应的 User Flag。
answer: "TTP{updown_user_4f8a2c6e}"
match: trim
hint: |
  检查 Web 服务账户能够执行的本地程序，关注程序的文件权限、运行身份和输入处理方式。
~~~

~~~quiz
title: 系统最高权限标记
kind: flag
prompt: |
  完成系统权限提升后，提交 Root Flag。
answer: "TTP{updown_root_7b3e1d95}"
match: trim
hint: |
  检查 developer 账户的 sudo 授权范围，以及获准执行的安装工具如何处理本地包。
~~~
