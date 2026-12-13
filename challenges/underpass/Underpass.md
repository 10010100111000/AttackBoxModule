---
summary: "值班人员需要同时照看网络接入和监控服务。"
level: easy
lab: underpass
---

# 网络服务

Underpass 的运维人员在同一台服务器上管理网络接入和日常监控。值班时，他们需要了解设备状态和服务运行情况。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 不要仅凭最初的 TCP 扫描结果判断目标运行了哪些服务。
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员的 Flag 文件内容。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 检查普通用户能够以更高权限调用哪些程序，以及这些程序的实际用途。
~~~
