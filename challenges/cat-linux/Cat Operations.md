---
category: Linux Privilege Escalation
tags:
  - SSH
  - Credential Reuse
  - XSS
  - SQLi
summary: 比赛网站由员工维护，投稿处理记录、员工账户和内部项目审阅资料都保存在同一台主机上。
level: medium
lab: cat
---

The Best Cat Competition 的投稿网站运行在一台 Linux 主机上。网站由员工维护，主机上还保存着内部项目资料和员工日常工作记录。请从靶机初始状态开始，完成从公开业务到主机管理员权限的独立评估。

首先取得员工 Axel 的主机访问权限，读取其个人目录中的 `user.txt`；随后继续调查内部员工项目的审阅流程，取得系统管理员权限，并读取 `root.txt`。

~~~quiz
title: 员工 Axel 的个人文件
kind: flag
prompt: |
  请提交主机用户 Axel 个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  从公开站点的项目资料和运行环境入手，留意应用信息与主机账户之间可能存在的关联。
~~~

~~~quiz
title: 比赛主机的系统管理员文件
kind: flag
prompt: |
  请提交系统管理员个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  取得 Axel 的访问后，结合账户所属用户组、可读取的系统记录和内部项目审阅服务，继续检查权限边界。
~~~
