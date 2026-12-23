---
category: Linux Privilege Escalation
tags:
  - Web Security
  - SQLi
  - Password Cracking
  - Command Injection
  - SUID
summary: 一套旧版网络配置管理系统保留着多个可达入口。沿着真实业务与本地权限边界继续探索，取得系统最终控制权。
level: medium
lab: quackerjack
---

这台网络配置管理主机仍在运行迁移前留下的旧服务。部分入口只是历史遗留，真正的问题藏在管理系统与主机权限之间。检查整台主机，从最初的外部访问开始，最终取得系统控制权。

~~~quiz
title: 归档配置记录
kind: flag
prompt: |
  提交从历史网络配置记录中取得的完整 Flag。
answer: "TTP{quackerjack_snippet_exposure_5c1a8d}"
match: trim
hint: |
  检查对外开放的管理应用及其数据查询边界。
~~~

~~~quiz
title: rConfig 服务账户记录
kind: flag
prompt: |
  提交在取得 Web 服务端本地执行权限后找到的完整 Flag。
answer: "TTP{quackerjack_apache_foothold_84d2f6}"
match: trim
hint: |
  获得本地执行上下文后，检查应用安装目录中的用户验证记录。
~~~

~~~quiz
title: 系统最终记录
kind: flag
prompt: |
  提交取得最高权限后找到的完整 Flag。
answer: "TTP{quackerjack_find_suid_root_3b9e71}"
match: trim
hint: |
  检查系统中具有特殊权限位的可执行文件。
~~~
