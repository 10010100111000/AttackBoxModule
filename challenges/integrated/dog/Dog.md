---
summary: 侦察一套真实的内容管理系统，逐步完成 Web 与 Linux 的综合安全挑战。
level: easy
lab: dog
---

# Dog

## 场景

Dog Blog 是一个分享养犬经验的小型网站，提供文章阅读、搜索和内容管理等功能。你已经获得这台 Linux 服务器的目标地址，请从公开服务和网站行为着手进行调查。

这是一台独立实验靶机；不要求访问其他平台的域名。请在实验网络中完成测试。

## 目标

三个 Flag 分别对应 Web 执行权限、普通 Linux 用户和 Root。它们位于同一台机器中，可以分别提交。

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
  审查本地权限配置，获得目标容器内 /root/root.txt。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 检查具有高权限的日常管理程序。
~~~
