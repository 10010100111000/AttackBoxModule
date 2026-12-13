---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Cron
  - SSH
  - Credential Reuse
  - Sudo
summary: "餐厅准备交班，接班的员工要核对当天的预约和同事留下的备注。"
level: hard
lab: yummy
---

# 餐厅运营

在 Yummy 订好餐桌后，客人可以回到个人页面查看预约。餐厅员工根据当天的预约安排座位，并给下一班同事留下交接备注。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
~~~
