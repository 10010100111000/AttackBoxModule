---
summary: 分析 Python 在线编辑器的实际执行环境并获得 Linux 服务账户 Flag。
level: easy
lab: code
---

# Python Editor

## 场景

目标网站提供 Python 代码编辑、运行、注册和片段保存功能。请调查应用的实际执行边界。

~~~quiz
title: User Flag
kind: flag
prompt: |
  获取运行网站的 Linux 账户中的 user.txt。
answer: "TTP{gsscvayhx3r4fhmk}"
match: trim
hint: 区分文本过滤与真实执行环境之间的安全边界。
~~~
