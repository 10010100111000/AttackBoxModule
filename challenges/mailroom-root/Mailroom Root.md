---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Strace
  - KeePass
summary: "Mailroom 运维团队希望从外部入口出发，全面验证内部账户、特权配置与主机最高权限边界。"
level: hard
lab: mailroom
---

Mailroom 服务器已纳入本次安全评估。请从给定目标独立开展调查，验证应用入口、本地账户隔离与特权配置的安全边界。

~~~quiz
title: 员工门户用户查询接口
kind: question
prompt: |
  在内部代码仓库 `mailroom/staff-portal` 中，用于根据邮箱与密码查询员工记录的 POST API 路径是什么？
answer: "/api/lookup"
match: ignore-case
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中保存的完整 Flag。
answer: "TTP{mailroom_user_matthew_8f3a1c2d}"
match: trim
hint: |
  留意页面底部提到的内部子域名与公开联系表单的处理流程，结合内部代码仓库中的查询与诊断逻辑绕过输入限制。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中保存的完整 Flag。
answer: "TTP{mailroom_root_tristan_4e9b7a10}"
match: trim
hint: |
  取得本地执行权限后排查系统账户、进程与特权命令授权配置，验证高权限账户的访问边界。
~~~
