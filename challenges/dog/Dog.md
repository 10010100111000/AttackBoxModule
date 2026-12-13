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
title: 博客服务的运行账户
kind: flag
prompt: |
  请提交运行 Dog Blog 的网站服务账户持有的完整 Web Flag。
answer: "TTP{giem5zadfcb5gg7a}"
match: trim
hint: 先辨认运行的网站组件，留意部署过程中可能公开的开发资料。
~~~

~~~quiz
title: 博客服务器的普通用户
kind: flag
prompt: |
  请提交 Dog Blog 主机上普通用户个人目录中的完整 User Flag。
answer: "TTP{lpbakw25gsygmukl}"
match: trim
hint: 有些口令可能被复用于不同服务。
~~~

~~~quiz
title: 博客服务器的系统管理员
kind: flag
prompt: |
  请提交 Dog Blog 主机系统管理员持有的完整 Root Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 检查具有高权限的日常管理程序。
~~~
