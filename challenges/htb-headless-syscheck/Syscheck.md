---
summary: "系统维护工具为普通用户提供便利，其执行权限是否符合运维职责？"
level: medium
lab: htb-headless
---

本题接续 Headless 的主机普通用户阶段。请检查当前账户承担的系统维护职责，核对相关程序和资料的权限，完成系统管理员阶段的验证。

可以复用 Report Review 中已经取得的普通用户访问。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较维护程序的运行身份与它所使用资料的管理权限。
~~~
