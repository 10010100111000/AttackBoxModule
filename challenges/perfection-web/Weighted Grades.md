---
category: Web Security
tags:
  - SSTI
summary: 一款看似普通的加权成绩工具，正在处理来自不同课程的输入数据。
level: easy
lab: perfection
---

# Weighted Grades

Perfection Learning Services 提供一个加权成绩计算工具，供学生整理不同课程项目的成绩与占比。请从公开网站开始，检查计算结果是否始终可信。

**访问入口：** `http://<靶机IP>:80/`。网站不需要额外的虚拟主机或本地 hosts 设置。

取得计算服务执行账户可访问的 User Flag。

~~~quiz
title: 取得计算服务账户的 Flag
kind: flag
prompt: |
  找到计算服务执行账户可读取的完整 Flag，并提交答案。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
~~~
