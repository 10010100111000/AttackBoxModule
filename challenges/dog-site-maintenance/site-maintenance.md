---
category: Linux Privilege Escalation
tags:
  - Information Disclosure
  - File Upload
  - Credential Reuse
  - SSH
  - Sudo
summary: 从 Dog Blog 的普通 Linux 用户权限出发，调查本机授权配置并获取 Root Flag。
level: easy
lab: dog
---

# Site Maintenance

Dog Blog 的旧服务器即将移交。负责维护的同事留下了一份简短的说明，但没有解释主机上的管理权限是如何配置的。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  提交 Web 服务阶段取得的完整 Flag。
answer: "TTP{giem5zadfcb5gg7a}"
match: trim
hint: |
  从公开服务开始调查，了解网站部署信息和应用账户的访问边界。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  提交普通 Linux 用户主目录中的完整 User Flag。
answer: "TTP{lpbakw25gsygmukl}"
match: trim
hint: |
  检查应用配置中保存的账户资料，并确认凭据是否被主机登录账户复用。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{sfb7bixnizrr7xl2}"
match: trim
hint: 调查用户被允许以更高权限启动的已有程序。
~~~
