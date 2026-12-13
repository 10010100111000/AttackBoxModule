---
category: Web Security
tags:
  - Command Injection
summary: "一份晶体结构文件进入了研究员的在线工作区。"
level: easy
lab: chemistry
---

# 晶体分析

研究人员把晶体结构文件交给 CIF Analyzer 处理。每个人都可以在自己的工作区里查看分析结果。

访问入口为 `http://<靶机IP>:5000/`。

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~
