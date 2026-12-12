---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
summary: Dog Blog 想确认，站点编辑的职责是否与主机管理权限分开。
level: easy
lab: dog
---

Dog Blog 发布养犬文章，由编辑维护内容，运维团队负责服务器。请检查这两类工作涉及的账户权限，分别提交 Web、User 和 Root Flag。

~~~quiz
title: Web
kind: flag
prompt: |
  在网站服务进程的权限下取得 Web Flag。
answer: "TTP{giem5zadfcb5gg7a}"
match: trim
hint: 先辨认运行的网站组件，留意部署过程中可能公开的开发资料。
~~~

~~~quiz
title: User
kind: flag
prompt: |
  取得目标 Linux 普通用户的权限，提交该用户主目录中的 user.txt。
answer: "TTP{lpbakw25gsygmukl}"
match: trim
hint: 有些口令可能被复用于不同服务。
~~~

~~~quiz
title: Root
kind: flag
prompt: |
  审查系统授权，提交系统最高权限阶段的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 检查具有高权限的日常管理程序。
~~~
