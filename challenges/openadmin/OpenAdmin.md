---
summary: "团队既要维护网络设备，也要照看几处业务站点。"
level: medium
lab: openadmin
---

# 网络管理平台

运维团队用 OpenNetAdmin 管理网络设备。除了设备资料，团队还需要照看这台服务器上托管的几个网站。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: 先了解实际组件和公开功能，再检查不同业务的访问条件。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: 检查普通用户参与系统维护时被授予的权限。
~~~
