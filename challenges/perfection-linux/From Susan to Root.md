---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
summary: "成绩计算器所在的教学服务器也需要日常维护。"
level: easy
lab: perfection
---

# 教学服务维护

Perfection 为学生提供加权成绩计算器。填好各科成绩和对应权重后，页面会显示计算结果。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员的 Flag 文件内容。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
~~~
